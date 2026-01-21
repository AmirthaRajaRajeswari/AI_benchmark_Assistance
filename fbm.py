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
    standard_dns = {8,10,15,20,25,32,40,50,65,80,100,150,200,250,300,350,400,450,500}
    found = set()
    found |= {int(x) for x in re.findall(r'DN\s*(\d+)', text)}
    nums = [int(x) for x in re.findall(r'\b\d+\b', text)]
    found |= {n for n in nums if n in standard_dns}
    found = sorted(found)
    return f"{found[0]}–{found[-1]} mm" if found else None

def extract_pressure_class_range(text):
    valid = {150,300,600,900,1500,2500}
    found = set()

    patterns = [r'Class\s*(\d+)', r'CL\s*(\d+)', r'ANSI\s*(\d+)']
    for p in patterns:
        found |= {int(x) for x in re.findall(p, text, re.IGNORECASE)}

    found |= {int(x) for x in re.findall(r'\b(150|300|600|900|1500|2500)\b', text)}

    found &= valid
    found = sorted(found)
    return f"ASME {found[0]}–{found[-1]}" if found else None


def extract_temperature_range(text):
    text = text.replace("–", "-")

    temps = [int(x) for x in re.findall(r'(-?\d+)\s*°?\s*C?', text)]
    temps = [t for t in temps if -253 <= t <= 1200]

    temps = sorted(set(temps))
    return f"{temps[0]} to {temps[-1]} °C" if temps else None

def extract_cv_torque_ranges(pdf_path):
    cv_vals, torque_vals = [], []

    try:
        tables = camelot.read_pdf(pdf_path, pages="all", flavor="stream")
    except:
        return None, None

    for table in tables:
        t = " ".join(table.df.astype(str).values.flatten()).lower()

        if "cv" in t:
            cv_vals += [
                float(n) for n in re.findall(r"\d+\.?\d*", t)
                if 0.1 <= float(n) <= 20000
            ]

        if "torque" in t:
            torque_vals += [
                float(n) for n in re.findall(r"\d+\.?\d*", t)
                if 1 <= float(n) <= 20000
            ]

    cv_range = f"{min(cv_vals)} – {max(cv_vals)}" if cv_vals else None
    torque_range = f"{min(torque_vals)} – {max(torque_vals)} Nm" if torque_vals else None

    return cv_range, torque_range


def extract_body_material(text):
    keys = ["WCB", "CF8", "CF8M", "A216", "A351", "Carbon Steel", "Stainless Steel"]
    found = [k for k in keys if k.lower() in text.lower()]
    return ", ".join(sorted(set(found))) if found else None

def extract_seat_material(text):
    keys = [
        "metal seat", "metal seated",
        "stellite", "carbide",
        "hardfaced", "hard faced"
    ]
    found = [k for k in keys if k.lower() in text.lower()]
    return ", ".join(sorted(set(found))) if found else None

def extract_configuration(text):
    t = text.lower()
    if "split body" in t or "two piece" in t or "2-piece" in t:
        return "Split body (2-piece)"
    return None

def extract_bore_type(text):
    t = text.lower()
    bore = []
    if "full bore" in t:
        bore.append("Full bore")
    if "reduced bore" in t:
        bore.append("Reduced bore")
    return " / ".join(bore) if bore else None

def extract_features(text):
    t = text.lower()
    features = []

    if "fire safe" in t:
        features.append("Fire-safe")
    if "anti static" in t or "anti-static" in t:
        features.append("Anti-static device")
    if "blowout" in t:
        features.append("Blowout-proof stem")
    if "iso 5211" in t:
        features.append("ISO 5211 mounting")
    if "cavity pressure relief" in t:
        features.append("Cavity pressure relief")

    return "; ".join(sorted(set(features))) if features else None

def extract_leakage_class(text):
    t = text.lower()
    if "class iv" in t:
        return "Class IV"
    if "class v" in t:
        return "Class V"
    if "iso 5208" in t:
        return "ISO 5208"
    return None

def extract_standards(text):
    stds = re.findall(r'API\s*\d+|ISO\s*\d+|ASME\s*B\d+\.?\d*', text)
    return "; ".join(sorted(set(stds))) if stds else None

def process_pdf(pdf_path, manufacturer):
    text = extract_text(pdf_path)
    cv_range, torque_range = extract_cv_torque_ranges(pdf_path)

    return {
        "manufacturer": manufacturer,
        "model": "Floating Ball Valve",
        "series": "Metal Seated Floating Ball Valve",

        "seat_type": "metal",
        "configuration": extract_configuration(text),
        "bore_type": extract_bore_type(text),

        "dn_nominal": extract_dn_range(text),
        "pressure_class": extract_pressure_class_range(text),
        "temperature_c": extract_temperature_range(text),

        "cv_value": cv_range,
        "torque_nm": torque_range,

        "body_material": extract_body_material(text),
        "seat_material": extract_seat_material(text),

        "leakage_class": extract_leakage_class(text),
        "features": extract_features(text),

        "end_connection": "Flanged" if "flanged" in text.lower() else None,
        "standards": extract_standards(text),
        "applications": None,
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
    ("Microfinish", "metal_seated/1054348182_Floating_Ball_Valve_Inc.pdf"),
    ("Emerson", "metal_seated/data-sheets-metaltite-metal-seated-ball-valves-data-sheet-ktm-en-en-5196424---------------emerson.pdf"),
    ("Dembla", "metal_seated/dembla-floating-ball-valve-8100----dembla.pdf"),
    ("L&T", "metal_seated/lt-process-ball-valves(1).pdf")
]

rows = [process_pdf(pdf, mfr) for mfr, pdf in PDF_LIST]
df_new = pd.DataFrame(rows)
append_to_excel(df_new)

print("Metal seated floating ball valves appended to Excel")








