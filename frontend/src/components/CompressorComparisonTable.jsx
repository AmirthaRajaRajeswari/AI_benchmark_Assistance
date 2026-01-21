export default function CompressorComparisonTable({ models }) {
  console.log("COMPRESSOR MODELS (FRONTEND):", models);

  if (!models || models.length === 0) return <p>No data available.</p>;

  const formatCell = (value) => {
    if (
      value === null ||
      value === undefined ||
      value === "" ||
      (Array.isArray(value) && value.length === 0) ||
      (typeof value === "object" &&
        !Array.isArray(value) &&
        Object.keys(value).length === 0) ||
      (typeof value === "string" && value.trim() === "")
    )
      return "-";

    // Range values
    if (value.min !== undefined && value.max !== undefined) {
      return `${value.min} - ${value.max}`;
    }

    // Plain object
    if (typeof value === "object" && !Array.isArray(value)) {
      return Object.values(value).join(" / ");
    }

    // Array
    if (Array.isArray(value)) {
      const arr = value
        .map((v) =>
          typeof v === "object" && v !== null
            ? Object.values(v).join(" / ")
            : v
        )
        .filter((v) => v !== null && v !== undefined && v !== "")
        .join(", ");

      return arr || "-";
    }

    return value;
  };

  return (
    <div className="table-wrapper">
      <table className="comparison-table">
        <thead>
          <tr>
            <th>Manufacturer</th>
            <th>Pressure (bar)</th>
            <th>Power (kW)</th>
            <th>Flow (m³/h)</th>
            <th>Cooling</th>
            <th>Applications</th>
          </tr>
        </thead>
        <tbody>
          {models.map((m, i) => (
            <tr key={i}>
              <td>{formatCell(m.manufacturer)}</td>
              <td>{formatCell(m.pressure_range_bar || m.pressure)}</td>
              <td>{formatCell(m.power_range_kw)}</td>
              <td>{formatCell(m.flow_range_m3h)}</td>
              <td>{formatCell(m.cooling)}</td>
              <td>{formatCell(m.applications)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
