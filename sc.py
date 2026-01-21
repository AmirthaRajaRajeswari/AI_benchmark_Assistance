import camelot
import pdfplumber
import pandas as pd
import re
import os

EXCEL_FILE = "compressors.xlsx"
SHEET_NAME = "compressors"

def min_max(values):
    if not values:
        return ""
    return f"{round(min(values),2)}–{round(max(values),2)}"


def extract_scroll_tables(pdf_path):
    pressure = []
    power = []
    flow = []

    tables = camelot.read_pdf(
        pdf_path,
        pages="all",
        flavor="stream"
    )

    for table in tables:
        df = table.df

        for _, row in df.iterrows():
            row_text = " ".join(row.astype(str))

            nums = [float(x) for x in re.findall(r"\d+\.?\d*", row_text)]
            if not nums:
                continue

            if len(nums) >= 7:
                pressure.append(nums[0])  
                flow.append(nums[3])        
                power.append(nums[5])   

    return {
        "pressure": pressure,
        "flow": flow,
        "power": power
    }


def extract_keywords(text, keywords):
    return "; ".join(k for k in keywords if k.lower() in text.lower())

def process_scroll_pdf(pdf_path, manufacturer):
    record = {
        "manufacturer": manufacturer,
        "product_type": "Compressor",
        "compressor_type": "Scroll",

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

    data = extract_scroll_tables(pdf_path)

    record["pressure_range_bar"] = min_max(data["pressure"])
    record["power_range_kw"] = min_max(data["power"])

    record["flow_range_m3h"] = min_max([x * 60 for x in data["flow"]])

    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            full_text += page.extract_text() or ""

    t = full_text.lower()

    record["lubrication"] = "Oil-free" if "oil-free" in t else ""
    record["cooling"] = "Air-cooled" if "air-cooled" in t or "air cooled" in t else ""
    record["drive_type"] = "Electric motor" if "motor" in t else ""

    record["standards"] = extract_keywords(
        t, ["ISO", "CE", "UL", "EN"]
    )

    record["application"] = extract_keywords(
        t, ["HVAC", "Industrial", "Process", "Refrigeration"]
    )

    return record

SCROLL_PDF_LIST = [
    ("Danfoss", "data/compressor/Danfoss_SZ_katalogus.pdf"),
    ("Altas Copco", "data/compressor/SF1-22_antwerp_leaflet_EN_2935084448.pdf"),
    ("Anest Iwata", "data/compressor/EN_Oil-free compressors_04.2021_E-Mail-.pdf")
]

rows = [process_scroll_pdf(pdf, mfr) for mfr, pdf in SCROLL_PDF_LIST]
df_scroll = pd.DataFrame(rows)

if os.path.exists(EXCEL_FILE):
    df_existing = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
    df_final = pd.concat([df_existing, df_scroll], ignore_index=True)
else:
    df_final = df_scroll

df_final.to_excel(EXCEL_FILE, sheet_name=SHEET_NAME, index=False)

print("Scroll compressor extraction completed successfully")