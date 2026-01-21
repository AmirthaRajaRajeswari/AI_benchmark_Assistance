export default function ValveTypeDropdown({ valveType, setValveType }) {
  return (
    <select value={valveType} onChange={(e) => setValveType(e.target.value)}>
      <option value="">Select valve type</option>
      <option value="soft">Soft Seated Floating Ball Valve</option>
      <option value="metal">Metal Seated Floating Ball Valve</option>
      <option value="cryogenic">Cryogenic Floating Ball Valve</option>
    </select>
  );
}
