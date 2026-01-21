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
    dns = []
    dns += [int(x) for x in re.findall(r'DN\s*(\d+)', text)]
    t = text.lower()
    if "nominal diameter" in t or "dimensions and weights" in t:
        nums = re.findall(r'\b\d+\b', text)
        for n in nums:
            n = int(n)
            if 5 <= n <= 200:
                dns.append(n)
    dns = sorted(set(dns))

    return f"{min(dns)}–{max(dns)} mm" if dns else None

def extract_pressure_class_range(text):
    classes = []

    classes += [int(x) for x in re.findall(r'(?:ASME\s*)?Class\s*(\d+)', text)]

    if "asme class" in text.lower():
        nums = re.findall(r'\b(150|300|600|900|1500|2500)\b', text)
        classes += [int(n) for n in nums]

    return f"ASME {min(classes)}–{max(classes)}" if classes else None

def extract_temperature_range(text):
    temps = [int(x) for x in re.findall(r'(-?\d+)\s*°?\s*C', text)]
    return f"{min(temps)} to {max(temps)} °C" if temps else None

def extract_cv_torque_ranges(pdf_path):
    cv_vals, torque_vals = [], []

    try:
        tables = camelot.read_pdf(pdf_path, pages="all", flavor="stream")
    except Exception:
        tables = []

    for table in tables:
        df = table.df.astype(str)
        t = " ".join(df.values.flatten()).lower()

        if "cv" in t:
            cv_vals += [float(n) for n in re.findall(r"\d+\.?\d*", t)]

        if "torque" in t:
            torque_vals += [float(n) for n in re.findall(r"\d+\.?\d*", t)]

    cv_range = f"{min(cv_vals)} – {max(cv_vals)}" if cv_vals else None
    torque_range = f"{min(torque_vals)} – {max(torque_vals)} Nm" if torque_vals else None

    return cv_range, torque_range

def extract_body_material(text):
    keys = ["WCB", "CF8", "CF8M", "A216", "A351", "Carbon Steel", "Stainless Steel"]
    found = [k for k in keys if k.lower() in text.lower()]
    return ", ".join(sorted(set(found))) if found else None

def extract_seat_material(text):
    keys = ["PTFE", "RPTFE", "PFA", "E-seat"]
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
    if "fugitive emission" in t or "iso 15848" in t:
        features.append("Low fugitive emissions")

    return "; ".join(sorted(set(features))) if features else None

def extract_leakage_class(text):
    t = text.lower()
    if "iso 5208" in t and "rate a" in t:
        return "ISO 5208 Rate A"
    if "api 598" in t:
        return "API 598"
    if "zero leakage" in t:
        return "Zero leakage"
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
        "series": "Soft Seated Floating Ball Valve",

        "seat_type": "soft",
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
    ("Emerson","soft_seated/data-sheets-series-eb1-split-body-floating-ball-valves-ktm-en-en-5196080-------emerson.pdf"),
    ("Walworth","soft_seated/Floating_ball_2016_1------------walworth.pdf"),
    ("IPC","soft_seated\IPBR-Ball-valve-Catalogue_May-23_V7_final_compressed-------IPC.pdf"),
    ("L&T","soft_seated\lt-process-ball-valves.pdf")
]

rows = [process_pdf(pdf, mfr) for mfr, pdf in PDF_LIST]
df_new = pd.DataFrame(rows)
append_to_excel(df_new)

print("Soft seated floating ball valves appended to Excel")
