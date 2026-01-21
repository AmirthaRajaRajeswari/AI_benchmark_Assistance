import { useState } from "react";

import ComparisonTable from "./components/ComparisonTable";
import PumpComparisonTable from "./components/PumpComparisonTable";
import CompressorComparisonTable from "./components/CompressorComparisonTable";

import ValveCharts from "./components/ValveCharts";
import PumpCharts from "./components/PumpCharts";
import CompressorCharts from "./components/CompressorCharts";

import CompressorTypeDropdown from "./components/CompressorTypeDropdown";

import AiRecommendationCard from "./components/AiRecommendationCard";

import {
  fetchValveComparison,
  fetchPumpComparison,
  fetchCompressorComparison
} from "./services/api";

import "./theme.css";

export default function App() {
  const [activeProduct, setActiveProduct] = useState("valve");

  const [valveType, setValveType] = useState("soft");
  const [pumpType, setPumpType] = useState("horizontal");
  const [compressorType, setCompressorType] = useState("");

  const [models, setModels] = useState([]);
  const [aiResult, setAiResult] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleCompare = async () => {
    try {
      setLoading(true);
      setError("");
      setModels([]);
      setAiResult(null);

      let data;

      if (activeProduct === "valve") {
        data = await fetchValveComparison(valveType);
      }

      if (activeProduct === "pump") {
        data = await fetchPumpComparison(pumpType);
      }

      if (activeProduct === "compressor") {
        data = await fetchCompressorComparison(compressorType);
      }

      setModels(data?.models || []);
      setAiResult(data?.recommendation || null);
    } catch {
      setError("Failed to load comparison data");
    } finally {
      setLoading(false);
    }
  };

  const handleTabChange = (product) => {
    setActiveProduct(product);
    setModels([]);
    setAiResult(null);
    setError("");
    setLoading(false);
  };

  return (
    <div className={`app-bg ${activeProduct}-theme`}>
      <div className="app-container">
        <header className="header">
          <h1>AI Benchmark Assistant</h1>
          <p>Mechanical product comparison</p>
        </header>

        <div className="tabs">
          {["valve", "pump", "compressor"].map((p) => (
            <button
              key={p}
              className={`tab ${activeProduct === p ? "active" : ""}`}
              onClick={() => handleTabChange(p)}
            >
              {p.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="card control-card">
          <div className="control-row">
            {activeProduct === "valve" && (
              <select
                value={valveType}
                onChange={(e) => setValveType(e.target.value)}
              >
                <option value="soft">Soft Seated Floating Ball Valve</option>
                <option value="metal">Metal Seated Floating Ball Valve</option>
                <option value="cryogenic">Cryogenic Floating Ball Valve</option>
              </select>
            )}

            {activeProduct === "pump" && (
              <select
                value={pumpType}
                onChange={(e) => setPumpType(e.target.value)}
              >
                <option value="horizontal">Horizontal Multistage Pump</option>
                <option value="vertical">Vertical Multistage Pump</option>
              </select>
            )}

            {activeProduct === "compressor" && (
              <CompressorTypeDropdown
                compressorType={compressorType}
                setCompressorType={setCompressorType}
              />
            )}

            <button
              className="primary-btn"
              onClick={handleCompare}
              disabled={loading}
            >
              Compare
            </button>
          </div>
        </div>

        {loading && (
          <div style={{ textAlign: "center", marginTop: 28 }}>
            Generating comparison...
          </div>
        )}

        {error && <p className="error">{error}</p>}

        {models.length > 0 && (
          <div className="card result-card">
            <h2>Comparison Result</h2>

            {activeProduct === "valve" && (
              <>
                <ComparisonTable models={models} />
                <ValveCharts models={models} />
              </>
            )}

            {activeProduct === "pump" && (
              <>
                <PumpComparisonTable models={models} />
                <PumpCharts models={models} />
              </>
            )}

            {activeProduct === "compressor" && (
              <>
                <CompressorComparisonTable models={models} />
                <CompressorCharts models={models} />
              </>
            )}
          </div>
        )}

        {aiResult && (
          <AiRecommendationCard
            result={aiResult}
            loading={loading}
            product={activeProduct}
          />
        )}

        {!loading && models.length === 0 && !error && (
          <p className="info" style={{ textAlign: "center", marginTop: 20 }}>
            Select options and click Compare.
          </p>
        )}
      </div>
    </div>
  );
}