import pdfplumber
import pandas as pd
import re
import os

EXCEL_FILE = "compressors.xlsx"
SHEET_NAME = "compressors"

def extract_range(text, unit):
    """
    Extract numeric range without units.
    Handles:
    - 10–35 bar
    - up to 35 bar
    - max. 35 bar
    """
    text = text.lower()

    m = re.search(rf"(\d+\.?\d*)\s*[–\-to]+\s*(\d+\.?\d*)\s*{unit}", text)
    if m:
        return f"{m.group(1)}–{m.group(2)}"

    m = re.search(rf"(?:up to|max\.?|maximum)\s*(\d+\.?\d*)\s*{unit}", text)
    if m:
        return f"0–{m.group(1)}"

    return ""

def extract_optional_range(text, unit):
    m = re.search(rf"(\d+\.?\d*)\s*[–\-to]+\s*(\d+\.?\d*)\s*{unit}", text.lower())
    if m:
        return f"{m.group(1)}–{m.group(2)}"
    return ""

def extract_from_text(text):
    t = text.lower()

    return {
        "pressure_range_bar": extract_range(t, "bar"),

        "stages": (
            "Single-stage" if "single stage" in t else
            "Two-stage" if "two stage" in t or "2-stage" in t else
            "Multi-stage" if "multi stage" in t else ""
        ),

        "lubrication": (
            "Oil-free" if "oil-free" in t else
            "Oil-lubricated" if "oil lubricated" in t else ""
        ),

        "cooling": (
            "Air-cooled" if "air cooled" in t else
            "Water-cooled" if "water cooled" in t else ""
        ),

        "drive_type": (
            "Electric motor" if "electric motor" in t else
            "Engine driven" if "engine driven" in t else ""
        ),

        "standards": "; ".join(
            s for s in ["API 618", "ISO", "CE"]
            if s.lower() in t
        ),

        "application": "; ".join(
            a for a in ["Industrial", "Chemical", "Oil & Gas", "Process"]
            if a.lower() in t
        ),

        "flow_range_m3h": extract_optional_range(t, "m3/h"),
        "power_range_kw": extract_optional_range(t, "kw"),
        "speed_rpm": extract_optional_range(t, "rpm"),
    }

def process_pdf(pdf_path, manufacturer):
    record = {
        "manufacturer": manufacturer,
        "product_type": "Compressor",
        "compressor_type": "Reciprocating",
        "pressure_range_bar": "",
        "stages": "",
        "lubrication": "",
        "cooling": "",
        "drive_type": "",
        "standards": "",
        "application": "",
        "flow_range_m3h": "",
        "power_range_kw": "",
        "speed_rpm": "",

        "source_pdf": os.path.basename(pdf_path)
    }

    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            full_text += page.extract_text() or ""

    extracted = extract_from_text(full_text)

    for k, v in extracted.items():
        record[k] = v

    return record

PDF_LIST = [
    ("Kaeser", "data/compressor/p414_ED.pdf_54-4921.pdf"),
    ("Atlas Copco", "data/compressor/HX_HN_series_leaflet_EN_Antwerp_2935052813.pdf"),
    ("ELGi", "data/compressor/Single-and-Two-Stage-Compressors.pdf")
]

rows = [process_pdf(pdf, mfr) for mfr, pdf in PDF_LIST]
df = pd.DataFrame(rows)

df.to_excel(EXCEL_FILE, sheet_name=SHEET_NAME, index=False)
print("extraction completed")
