export default function ComparisonTable({ models }) {
  if (!models || models.length === 0) {
    return <p>No data available.</p>;
  }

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

  if (value.min !== undefined && value.max !== undefined) {
    return `${value.min} - ${value.max}`;
  }

  if (typeof value === "object" && !Array.isArray(value)) {
    return Object.values(value).join(" / ");
  }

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
            <th>DN</th>
            <th>Pressure Class</th>
            <th>Temperature</th>
            <th>Cv</th>
            <th>Torque</th>
            <th>Leakage Class</th>
            <th>End Connection</th>
            <th>Features</th>
          </tr>
        </thead>

        <tbody>
          {models.map((m, i) => (
            <tr key={i}>
              <td>{formatCell(m.manufacturer)}</td>
              <td>{formatCell(m.dn_range)}</td>
              <td>{formatCell(m.pressure_class)}</td>
              <td>{formatCell(m.temperature)}</td>
              <td>{formatCell(m.cv)}</td>
              <td>{formatCell(m.torque)}</td>
              <td>{formatCell(m.leakage_class)}</td>
              <td>{formatCell(m.end_connection)}</td>
              <td>{formatCell(m.features)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
