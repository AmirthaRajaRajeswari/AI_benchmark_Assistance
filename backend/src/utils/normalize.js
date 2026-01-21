/**
 * Safely parse numeric ranges like:
 * "15–250 mm", "-196 to 300 °C", "1.0 – 10000"
 */
function parseRange(rangeStr) {
  if (!rangeStr || typeof rangeStr !== "string") return null;

  const nums = rangeStr.match(/-?\d+\.?\d*/g);
  if (!nums || nums.length < 2) return null;

  return {
    min: Number(nums[0]),
    max: Number(nums[1])
  };
}

/* =====================================================================
   VALVE NORMALIZATION
===================================================================== */
function normalizeValve(row) {
  const series = (row.series || "").toLowerCase();
  const seatMat = (row.seat_material || "").toLowerCase();

  /* ---------- Seat Type ---------- */
  let seat_type = row.seat_type;
  if (!seat_type) {
    if (
      series.includes("soft") ||
      seatMat.includes("ptfe") ||
      seatMat.includes("rptfe") ||
      seatMat.includes("pfa") ||
      seatMat.includes("peek") ||
      seatMat.includes("pctfe")
    ) {
      seat_type = "soft";
    } else if (
      series.includes("metal") ||
      seatMat.includes("metal") ||
      seatMat.includes("stellite") ||
      seatMat.includes("carbide")
    ) {
      seat_type = "metal";
    }
  }

  /* ---------- Service Type ---------- */
  let service_type = row.service_type;
  if (!service_type) {
    service_type = series.includes("cryogenic")
      ? "cryogenic"
      : "standard";
  }

  /* ---------- Header Normalization ---------- */
  const dn =
    row.dn_nominal ||
    row.dn ||
    row.DN ||
    row["DN Range"] ||
    row["dn_range"];

  const temperature =
    row.temperature_c ||
    row.temperature ||
    row["Temperature Range"];

  const cv = row.cv_value || row.cv || row["CV"];
  const torque = row.torque_nm || row.torque || row["Torque (Nm)"];
  const end_connection = row.end_connection || row["End Connection"] || "";

  const features = Array.isArray(row.features)
    ? row.features
    : typeof row.features === "string"
      ? row.features.split(";").map(f => f.trim())
      : [];

  const standards = Array.isArray(row.standards)
    ? row.standards
    : typeof row.standards === "string"
      ? row.standards.split(";").map(s => s.trim())
      : [];

  return {
    manufacturer: row.manufacturer || "",
    model: row.model || "Floating Ball Valve",
    series: row.series || "",
    product_type: "valve",

    seat_type: seat_type ? seat_type.toLowerCase() : "",
    service_type: service_type.toLowerCase(),

    dn_range: dn || "",
    dn_numeric: parseRange(dn),

    pressure_class: row.pressure_class || "",

    temperature: temperature || "",
    temperature_numeric: parseRange(temperature),

    cv: cv || "",
    cv_numeric: parseRange(cv),

    torque: torque || "",
    torque_numeric: parseRange(torque),

    leakage_class: row.leakage_class || "",
    end_connection,

    body_material: row.body_material || "",
    seat_material: row.seat_material || "",

    features,
    standards,

    source_pdf: row.source_pdf || ""
  };
}

/* =====================================================================
   PUMP NORMALIZATION
===================================================================== */
function normalizePump(p) {
  return {
    manufacturer: p.manufacturer || "",
    series: p.series || "",
    orientation: p.orientation || p.pump_type || "",

    flow_range_m3h: p.flow_range_m3h || "",
    head_range_m: p.head_range_m || "",
    npsh_m: p.npsh_m || "",
    power_range_kw: p.power_range_kw || "",
    frequency_hz: p.frequency_hz || "",

    /* ---------- Applications (FIXED) ---------- */
    applications: (() => {
      if (!p.applications) return [];

      // Already an array
      if (Array.isArray(p.applications)) {
        return p.applications
          .map(a => String(a).trim())
          .filter(Boolean);
      }

      // String: "['A','B']" OR "A, B, C"
      if (typeof p.applications === "string") {
        return p.applications
          .replace(/[\[\]']/g, "") // remove [ ] '
          .split(",")
          .map(a => a.trim())
          .filter(Boolean);
      }

      return [];
    })()
  };
}

/* =====================================================================
   COMPRESSOR NORMALIZATION (Scroll / Screw / Reciprocating ONLY)
===================================================================== */
function normalizeCompressor(c) {
  const type = (c.compressor_type || "").toLowerCase();

  if (type.includes("centrifugal")) return null;

  return {
    manufacturer: c.manufacturer || "",
    compressor_type: c.compressor_type || "",
    product_type: "compressor",

    /* ---------- PERFORMANCE ---------- */
    pressure_range_bar: c.pressure_range_bar || "",
    pressure_numeric: parseRange(c.pressure_range_bar),

    flow_range_m3h: c.flow_range_m3h || "",
    flow_numeric: parseRange(c.flow_range_m3h),

    power_range_kw: c.power_range_kw || "",
    power_numeric: parseRange(c.power_range_kw),

    /* ---------- CONFIGURATION ---------- */
    stages: c.stages || "",
    lubrication: c.lubrication || "",
    cooling: c.cooling || "",
    drive_type: c.drive_type || "",

    /* ---------- STANDARDS ---------- */
    standards: (() => {
      if (!c.standards) return [];

      if (Array.isArray(c.standards)) return c.standards;

      if (typeof c.standards === "string") {
        return c.standards
          .split(";")
          .map(s => s.trim())
          .filter(Boolean);
      }

      return [];
    })(),

    /* ---------- APPLICATIONS ---------- */
    applications: (() => {
      if (!c.application) return [];

      if (Array.isArray(c.application)) return c.application;

      if (typeof c.application === "string") {
        return c.application
          .split(";")
          .map(a => a.trim())
          .filter(Boolean);
      }

      return [];
    })(),

    source_pdf: c.source_pdf || ""
  };
}

module.exports = {
  normalizeValve,
  normalizePump,
  normalizeCompressor,
  parseRange
};

