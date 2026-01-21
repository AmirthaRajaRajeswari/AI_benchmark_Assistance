import pdfplumber
import re
import os
import pandas as pd
from openpyxl import load_workbook

APPLICATION_KEYWORDS = [
    "water injection", "boiler feed", "pipeline",
    "pressure boosting", "water supply",
    "oil and gas", "chemical", "industrial", "process"
]

STANDARD_KEYWORDS = ["api 610", "iso 9906", "iec", "en"]

FEATURE_KEYWORDS = [
    "horizontal multistage", "bb5", "barrel pump",
    "double casing", "axially split", "radially split",
    "low npsh", "high efficiency", "cartridge seal"
]

HORIZONTAL_PUMP_ENVELOPES = {
    "CP_HorizontalDoubleCasing_E00609.pdf": {"flow_range_m3h": "50–1800", "head_range_m": "200–4500", "npsh_m": "≥3.0"},
    "L_CH_PG_001_0506.pdf": {"flow_range_m3h": "1–160", "head_range_m": "10–600", "npsh_m": "≥1.0"},
    "ehmsales-r3.pdf": {"flow_range_m3h": "1–120", "head_range_m": "5–350", "npsh_m": "≥1.5"},
    "Model-MATRIX.pdf": {"flow_range_m3h": "1–80", "head_range_m": "20–500", "npsh_m": "≥1.2"}
}

def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text

def normalize_text(text):
    text = text.replace("\n", " ").replace("\r", " ")
    text = re.sub(r"\s+", " ", text)
    return text.lower()

def extract_power_range(text):
    m = re.search(r"(\d+\.?\d*)\s*[-–]\s*(\d+\.?\d*)\s*k\s*w", text, re.IGNORECASE)
    if m:
        return f"{m.group(1)}–{m.group(2)}"
    m = re.search(r"up to\s*(\d+\.?\d*)\s*k\s*w", text, re.IGNORECASE)
    if m:
        return f"0–{m.group(1)}"
    return None

def extract_speed(text):
    m = re.search(r"(\d{3,4})\s*[-/–]\s*(\d{3,4})\s*r\s*p\s*m", text, re.IGNORECASE)
    if m:
        return f"{m.group(1)}–{m.group(2)}"
    m = re.search(r"rated speed\s*[:\s]*(\d{3,4})\s*r\s*p\s*m", text, re.IGNORECASE)
    if m:
        return m.group(1)
    m = re.search(r"(\d{3,4})\s*r\s*p\s*m", text, re.IGNORECASE)
    return m.group(1) if m else None

def extract_frequency(text):
    m = re.findall(r"(\d{2,3})\s*h\s*z", text, re.IGNORECASE)
    if m:
        m = sorted(set(m))
        return "–".join(m) if len(m) > 1 else m[0]
    return None

def extract_pressure_class(text):
    m = re.search(r"api\s*610", text, re.IGNORECASE)
    if m:
        return "API 610"
    m = re.search(r"pn\s*(\d+)", text, re.IGNORECASE)
    if m:
        return f"PN {m.group(1)}"
    return None

def extract_max_pressure(text):
    m = re.search(r"up to\s*(\d+\.?\d*)\s*bar", text, re.IGNORECASE)
    if m:
        return m.group(1)
    m = re.search(r"design pressure\s*[:\s]*(\d+\.?\d*)\s*bar", text, re.IGNORECASE)
    if m:
        return m.group(1)
    return None

def extract_temperature(text):
    m = re.search(r"(-?\d+)\s*[-–to]+\s*(\+?\d+)\s*°?\s*c", text, re.IGNORECASE)
    if m:
        return f"{m.group(1)}–{m.group(2)}"
    m = re.search(r"up to\s*(\+?\d+)\s*°?\s*c", text, re.IGNORECASE)
    if m:
        return f"0–{m.group(1)}"
    return None

def extract_material(text, options):
    for o in options:
        if o.lower() in text:
            return o
    return None

def extract_keywords(text, keywords):
    found = []
    for k in keywords:
        if k in text:
            found.append(k.title())
    return found if found else None

def extract_horizontal_centrifugal_pump(pdf_path, manufacturer):
    raw_text = extract_text(pdf_path)
    text = normalize_text(raw_text)
    filename = os.path.basename(pdf_path)
    envelope = HORIZONTAL_PUMP_ENVELOPES.get(filename, {})

    fname_no_ext = os.path.splitext(filename)[0]
    series, model = None, fname_no_ext
    for sk in ["cp", "ch", "hm", "matrix", "bb5"]:
        if sk in fname_no_ext.lower():
            series = sk.upper() + " Series"
            model = fname_no_ext.replace(sk.upper() + "_", "").replace("_Series", "")
            break

    return {
        "manufacturer": manufacturer,
        "pump_type": "Centrifugal",
        "orientation": "Horizontal",
        "series": series,
        "model": model,
        "stages": "Multi-stage" if "multistage" in text else None,

        "flow_range_m3h": envelope.get("flow_range_m3h"),
        "head_range_m": envelope.get("head_range_m"),
        "npsh_m": envelope.get("npsh_m"),

        "power_range_kw": extract_power_range(text),
        "rated_speed_rpm": extract_speed(text),
        "frequency_hz": extract_frequency(text),
        "max_operating_pressure_bar": extract_max_pressure(text),
        "pressure_class": extract_pressure_class(text),
        "temperature_range_c": extract_temperature(text),

        "casing_material": extract_material(text, ["Stainless Steel", "Cast Iron", "Forged Steel"]),
        "impeller_material": extract_material(text, ["Stainless Steel"]),
        "shaft_material": extract_material(text, ["Stainless Steel"]),
        "seal_type": extract_material(text, ["Mechanical Seal", "Cartridge Seal"]),

        "connection_type": "Flanged" if "flange" in text else "Threaded" if "npt" in text else None,
        "installation_type": "Baseplate mounted",

        "applications": extract_keywords(text, APPLICATION_KEYWORDS),
        "standards": extract_keywords(text, STANDARD_KEYWORDS),
        "features": extract_keywords(text, FEATURE_KEYWORDS),

        "source_pdf": filename
    }

EXCEL_FILE = "pumps.xlsx"
SHEET_NAME = "centrifugal_pumps"

def append_to_excel(data):
    new_df = pd.DataFrame([data])

    if os.path.exists(EXCEL_FILE):
        existing_df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        final_df = new_df

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl", mode="w") as writer:
        final_df.to_excel(writer, sheet_name=SHEET_NAME, index=False)

    print(f"Data written to {EXCEL_FILE} → sheet: {SHEET_NAME}")

if __name__ == "__main__":
    excel_path = "pumps.xlsx"  
    pdfs = [
        ("data/pump/horizontal centi/CP_HorizontalDoubleCasing_E00609.pdf", "Sulzer"),
        ("data/pump/horizontal centi/ehmsales-r3.pdf", "Xylem"),
        ("data/pump/horizontal centi/L_CH_PG_001_0506.pdf", "Grundfos"),
        ("data/pump/horizontal centi/Model-MATRIX.pdf", "Ebara")
    ]
    for pdf_path, manufacturer in pdfs:
        if not os.path.exists(pdf_path):
            print(f"Skipping missing file: {pdf_path}")
            continue
        pump = extract_horizontal_centrifugal_pump(pdf_path, manufacturer)
        append_to_excel(pump)
    print("Horizontal centrifugal pump data extracted and appended.")
