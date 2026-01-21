import fitz
import pandas as pd
import re
import os
import camelot

EXCEL_FILE = "floating_ball_valve.xlsx"
SHEET_NAME = "floating_ball"

def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    return "\n".join(page.get_text() for page in doc)

def extract_dn_range(text):
    standard_dns = {8,10,15,20,25,32,40,50,65,80,100,150,200,250,300}
    found = set()
    found |= {int(x) for x in re.findall(r'DN\s*(\d+)', text)}
    inch_map = {
        "1/2": 15, "3/4": 20, "1": 25, "1-1/2": 40,
        "2": 50, "3": 80, "4": 100, "6": 150, "8": 200, "10": 250
    }
    for inch, dn in inch_map.items():
        if inch in text:
            found.add(dn)

    found &= standard_dns
    found = sorted(found)

    return f"{found[0]}–{found[-1]} mm" if found else None

def extract_pressure_class_range(text):
    valid = {150,300,600,900,1500}
    found = set()

    patterns = [r'Class\s*(\d+)', r'CL\s*(\d+)', r'ANSI\s*(\d+)']
    for p in patterns:
        found |= {int(x) for x in re.findall(p, text, re.IGNORECASE)}

    found &= valid
    found = sorted(found)

    return f"ASME {found[0]}–{found[-1]}" if found else None

def extract_temperature_range(text):
    text = text.replace("–", "-")

    temps = [int(x) for x in re.findall(r'(-?\d+)\s*°?\s*C?', text)]
    temps = [t for t in temps if -253 <= t <= 300]

    if not temps:
        return None, None

    return min(temps), max(temps)


def is_cryogenic(text):
    t = text.lower()

    keywords = [
        "cryogenic",
        "extended bonnet",
        "low temperature",
        "bs 6364"
    ]

    if any(k in t for k in keywords):
        return True

    temps = [int(x) for x in re.findall(r'(-?\d+)\s*°?\s*C', text)]
    return any(t <= -46 for t in temps)

def extract_cv_torque_ranges(pdf_path):
    cv_vals, torque_vals = [], []

    try:
        tables = camelot.read_pdf(pdf_path, pages="all", flavor="stream")
    except:
        return None, None

    for table in tables:
        text = " ".join(table.df.astype(str).values.flatten()).lower()

        if "cv" in text:
            cv_vals += [float(n) for n in re.findall(r"\d+\.?\d*", text) if 0.1 <= float(n) <= 10000]

        if "torque" in text:
            torque_vals += [float(n) for n in re.findall(r"\d+\.?\d*", text) if 1 <= float(n) <= 20000]

    return (
        f"{min(cv_vals)} – {max(cv_vals)}" if cv_vals else None,
        f"{min(torque_vals)} – {max(torque_vals)} Nm" if torque_vals else None
    )

def extract_body_material(text):
    keys = ["LF2", "CF8", "CF8M", "LCC", "Stainless Steel"]
    found = [k for k in keys if k.lower() in text.lower()]
    return ", ".join(sorted(set(found))) if found else None

def extract_seat_material(text):
    keys = ["PTFE", "PCTFE", "RPTFE", "PEEK"]
    found = [k for k in keys if k.lower() in text.lower()]
    return ", ".join(sorted(set(found))) if found else None

def extract_features(text):
    t = text.lower()
    features = []

    if any(k in t for k in ["extended bonnet", "extended stem", "cryogenic extension"]):
        features.append("Extended bonnet")
    if "fire safe" in t:
        features.append("Fire-safe")
    if "anti static" in t or "anti-static" in t:
        features.append("Anti-static device")
    if "blowout" in t:
        features.append("Blowout-proof stem")

    return "; ".join(sorted(set(features))) if features else None

def extract_leakage_class(text):
    t = text.lower()
    if "iso 5208" in t and "rate a" in t:
        return "ISO 5208 Rate A"
    if "api 598" in t:
        return "API 598"
    return None

def extract_standards(text):
    stds = re.findall(r'API\s*\d+|ISO\s*\d+|ASME\s*B\d+\.?\d*|BS\s*6364', text)
    return "; ".join(sorted(set(stds))) if stds else None

def process_pdf(pdf_path, manufacturer):
    text = extract_text(pdf_path)
    if not is_cryogenic(text):
        return None

    cv_range, torque_range = extract_cv_torque_ranges(pdf_path)
    t_min, t_max = extract_temperature_range(text)

    return {
        "manufacturer": manufacturer,
        "model": "Floating Ball Valve",
        "series": "Cryogenic Floating Ball Valve",

        "seat_type": "soft",
        "service_type": "cryogenic",

        "dn_nominal": extract_dn_range(text),
        "pressure_class": extract_pressure_class_range(text),
        "temperature_c": f"{t_min} to {t_max} °C",

        "cv_value": cv_range,
        "torque_nm": torque_range,

        "body_material": extract_body_material(text),
        "seat_material": extract_seat_material(text),

        "leakage_class": extract_leakage_class(text),
        "features": extract_features(text),

        "end_connection": "Flanged" if "flanged" in text.lower() else None,
        "standards": extract_standards(text),
        "applications": "Cryogenic service; LNG; Industrial gases",
        "source_pdf": os.path.basename(pdf_path)
    }

def append_to_excel(new_df):
    if os.path.exists(EXCEL_FILE):
        existing_df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        final_df = new_df

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl", mode="w") as writer:
        final_df.to_excel(writer, sheet_name=SHEET_NAME, index=False)

PDF_LIST = [
    ("Emerson", "Cryogenic/data-sheets-ktm-novatite-extreme-cryogenic-ball-valves-en-11767296---------------emerson.pdf"),
    ("L&T", "Cryogenic/lt-valves-cryogenic-valves.pdf"),
    ("Neway", "Cryogenic/Cryogenic Ball Valves--neway.pdf"),
    ("Microfinish","Cryogenic/1054348182_Floating_Ball_Valve_Inc.pdf")
]

rows = []

for mfr, pdf in PDF_LIST:
    row = process_pdf(pdf, mfr)
    if row:
        rows.append(row)

df_new = pd.DataFrame(rows)
append_to_excel(df_new)

print("Cryogenic floating ball valves appended to Excel")