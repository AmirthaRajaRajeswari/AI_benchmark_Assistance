import pdfplumber
import re
import os
import pandas as pd

EXCEL_FILE = "pumps.xlsx"
SHEET_NAME = "centrifugal_pumps"


PUMP_ENVELOPES = {
    "99301179_06.2025_CR DB_GB_50 Hz_online.pdf": {
        "flow_range_m3h": "0.5–30",
        "head_range_m": "5–250",
        "npsh_m": "≥1.0",
        "envelope_basis": "Grundfos CR performance curves (50 Hz)"
    },
    "Model-EVM-series-1.pdf": {
        "flow_range_m3h": "0.5–64",
        "head_range_m": "10–250",
        "npsh_m": "≥1.2",
        "envelope_basis": "Ebara EVM / EVMS performance range"
    },
    "VMS_Vertical_Multi_Stage_Pumps_TDS (1).pdf": {
        "flow_range_m3h": "0.2–160",
        "head_range_m": "3–254",
        "npsh_m": "≥0.6",
        "envelope_basis": "Sulzer VMS working range"
    },
    "e-sv-60hz-technical-brochure-besv60-r16.pdf": {
        "flow_range_m3h": "1–180",
        "head_range_m": "5–300",
        "npsh_m": "≥1.5",
        "envelope_basis": "Ebara e-SV 60 Hz brochure"
    }
}

PUMP_PDFS = [
    ("Grundfos", "data/pump/vertical centi/99301179_06.2025_CR DB_GB_50 Hz_online.pdf"),
    ("Xylem", "data/pump/vertical centi/e-sv-60hz-technical-brochure-besv60-r16.pdf"),
    ("Ebara", "data/pump/vertical centi/Model-EVM-series-1.pdf"),
    ("Sulzer", "data/pump/vertical centi/VMS_Vertical_Multi_Stage_Pumps_TDS (1).pdf")
]

def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t.lower() + "\n"
    return text

def extract_frequency(text):
    freqs = re.findall(r"(\d+)\s*hz", text)
    if not freqs:
        return None
    freqs = sorted(set(freqs))
    return freqs[0] if len(freqs) == 1 else "–".join(freqs)


def extract_power_range(text):
    m = re.search(r"(\d+\.?\d*)\s*[-–]\s*(\d+\.?\d*)\s*kw", text)
    return f"{m.group(1)}–{m.group(2)}" if m else None


def extract_speed(text):
    m = re.search(r"(\d{4})\s*rpm", text)
    return m.group(1) if m else None


def extract_pressure(text):
    m = re.search(r"(\d+)\s*bar", text)
    return m.group(1) if m else None


def extract_pressure_class(text):
    m = re.search(r"pn\s*(\d+)", text)
    return f"PN {m.group(1)}" if m else None


def extract_temperature(text):
    m = re.search(r"(-?\d+)\s*to\s*(\d+)\s*°?c", text)
    return f"{m.group(1)}–{m.group(2)}" if m else None


def extract_material(text, options):
    for o in options:
        if o.lower() in text:
            return o
    return None


APPLICATION_KEYWORDS = [
    "water supply",
    "pressure boosting",
    "industrial",
    "process water"
]

STANDARD_KEYWORDS = [
    "iso 9906",
    "iec",
    "en"
]

FEATURE_KEYWORDS = [
    "vertical multistage",
    "inline",
    "low npsh",
    "high efficiency",
    "cartridge seal"
]


def extract_keywords(text, keywords):
    found = []
    for k in keywords:
        if k in text:
            found.append(k.title())
    return found if found else None


def extract_vertical_centrifugal_pump(pdf_path, manufacturer):
    text = extract_text(pdf_path)
    filename = os.path.basename(pdf_path)
    envelope = PUMP_ENVELOPES.get(filename, {})

    return {
        "manufacturer": manufacturer,
        "pump_type": "Centrifugal",
        "orientation": "Vertical",
        "series": filename.split("_")[0],
        "model": "Vertical Multistage Series",
        "stages": "Multi-stage",

        "flow_range_m3h": envelope.get("flow_range_m3h"),
        "head_range_m": envelope.get("head_range_m"),
        "npsh_m": envelope.get("npsh_m"),

        "power_range_kw": extract_power_range(text),
        "rated_speed_rpm": extract_speed(text),
        "frequency_hz": extract_frequency(text),

        "max_operating_pressure_bar": extract_pressure(text),
        "pressure_class": extract_pressure_class(text),
        "temperature_range_c": extract_temperature(text),

        "casing_material": extract_material(text, ["Stainless Steel", "Cast Iron"]),
        "impeller_material": extract_material(text, ["Stainless Steel"]),
        "shaft_material": extract_material(text, ["Stainless Steel"]),
        "seal_type": extract_material(text, ["Mechanical Seal"]),

        "connection_type": "Flanged" if "flange" in text else None,
        "installation_type": "Inline" if "inline" in text else "Vertical mounted",

        "applications": extract_keywords(text, APPLICATION_KEYWORDS),
        "standards": extract_keywords(text, STANDARD_KEYWORDS),
        "features": extract_keywords(text, FEATURE_KEYWORDS),

        "source_pdf": filename
    }

def append_to_excel(new_df):
    """
    Safe Excel writer:
    - Creates new file if not exists
    - Appends ONLY if file is valid
    - Avoids pandas zip reader bug
    """

    if os.path.exists(EXCEL_FILE):
        try:
            existing_df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
            final_df = pd.concat([existing_df, new_df], ignore_index=True)
        except Exception:
            final_df = new_df
    else:
        final_df = new_df

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl", mode="w") as writer:
        final_df.to_excel(writer, sheet_name=SHEET_NAME, index=False)

if __name__ == "__main__":
    rows = []

    for manufacturer, pdf_path in PUMP_PDFS:
        if not os.path.exists(pdf_path):
            print(f"Skipping missing file: {pdf_path}")
            continue

        rows.append(extract_vertical_centrifugal_pump(pdf_path, manufacturer))
        print(f"Processed: {os.path.basename(pdf_path)}")

    df_new = pd.DataFrame(rows)
    append_to_excel(df_new)

    print("Vertical centrifugal pump data appended to Excel")
