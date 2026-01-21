export default function ProductTabs({ product, setProduct }) {
  return (
    <div>
      {["valve", "pump", "compressor"].map(p => (
        <button
          key={p}
          className={product === p ? "active" : ""}
          onClick={() => setProduct(p)}
        >
          {p.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
