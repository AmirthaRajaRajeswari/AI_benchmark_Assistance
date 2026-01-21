export default function CompressorTypeDropdown({ compressorType, setCompressorType }) {
  return (
    <select
      value={compressorType}
      onChange={(e) => setCompressorType(e.target.value)}
    >
      <option value="Reciprocating">Reciprocating Compressors</option>
      <option value="Scroll">Scroll Compressors</option>
      <option value="Screw">Screw Compressors</option>
    </select>
  );
}
