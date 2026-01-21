import React from "react";

export default function PumpTypeDropdown({ pumpType, setPumpType }) {
  return (
    <select value={pumpType} onChange={(e) => setPumpType(e.target.value)}>
      <option value="">Select pump type</option>
      <option value="horizontal">Horizontal Centrifugal Pump</option>
      <option value="vertical">Vertical Centrifugal Pump</option>
    </select>
  );
}
