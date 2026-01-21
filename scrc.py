import camelot
import pdfplumber
import pandas as pd
import re
import os

EXCEL_FILE = "compressors.xlsx"
SHEET_NAME = "compressors"

def min_max(nums):
    if not nums:
        return ""
    return f"{round(min(nums),2)}–{round(max(nums),2)}"


def extract_numbers(text):
    return [float(x) for x in re.findall(r"\d+\.?\d*", text)]


def extract_keywords(text, keywords):
    return "; ".join(k for k in keywords if k.lower() in text.lower())

def extract_screw_tables(pdf_path):
    pressure = []
    flow = []
    power = []

    tables = camelot.read_pdf(
        pdf_path,
        pages="all",
        flavor="stream"
    )

    for table in tables:
        df = table.df

        for _, row in df.iterrows():
            row_text = " ".join(row.astype(str))
            nums = extract_numbers(row_text)
            if len(nums) >= 5:
                pressure.append(nums[0])   
                flow.append(nums[2])      
                power.append(nums[3])    

    return pressure, flow, power

def process_screw_pdf(pdf_path, manufacturer):
    record = {
        "manufacturer": manufacturer,
        "product_type": "Compressor",
        "compressor_type": "Screw",

        "pressure_range_bar": "",
        "flow_range_m3h": "",
        "power_range_kw": "",

        "lubrication": "",
        "cooling": "",
        "drive_type": "",
        "standards": "",
        "application": "",

        "stages": "",
        "speed_rpm": "",
        "source_pdf": os.path.basename(pdf_path)
    }

    pressure, flow, power = extract_screw_tables(pdf_path)

    record["pressure_range_bar"] = min_max(pressure)
    record["power_range_kw"] = min_max(power)

    record["flow_range_m3h"] = min_max(
        [f * 60 for f in flow] if flow else []
    )

    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            full_text += page.extract_text() or ""

    t = full_text.lower()

    record["lubrication"] = (
        "Oil-free" if "oil-free" in t else
        "Oil-lubricated" if "oil lubricated" in t else ""
    )

    record["cooling"] = (
        "Air-cooled" if "air-cooled" in t or "air cooled" in t else
        "Water-cooled" if "water-cooled" in t else ""
    )

    record["drive_type"] = "Electric motor" if "motor" in t else ""

    record["standards"] = extract_keywords(
        t, ["ISO", "CE", "ASME", "API"]
    )

    record["application"] = extract_keywords(
        t, ["Industrial", "Process", "Chemical", "Manufacturing"]
    )

    return record

SCREW_PDF_LIST = [
    ("Chicago Pneumatic", "data/compressor/CP_Screws_below_37kW_leaflet_ENG_6999610420.pdf"),
    ("ELGi", "data/compressor/EG-Premium-90-160-catalogue_India.pdf"),
    ("Altas Copco", "data/compressor/GA30-90_antwerp_leaflet_EN_2935089249.pdf")
]

rows = [process_screw_pdf(pdf, mfr) for mfr, pdf in SCREW_PDF_LIST]
df_screw = pd.DataFrame(rows)

if os.path.exists(EXCEL_FILE):
    df_existing = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
    df_final = pd.concat([df_existing, df_screw], ignore_index=True)
else:
    df_final = df_screw

df_final.to_excel(EXCEL_FILE, sheet_name=SHEET_NAME, index=False)

print("Screw compressor data appended successfully")
