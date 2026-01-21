export default function AiRecommendationCard({ result, loading, product }) {
  if (loading) {
    return (
      <div className="ai-card loading">
        <p></p>
      </div>
    );
  }

  if (!result) return null;

  return (
    <div className="card ai-card">
      <h2>AI Recommendation</h2>

      {/* BEST MODEL */}
      <div className="ai-section ai-box best-model-box">
        <h3>Best Model </h3>
        <p className="highlight">{result.best_model}</p>
      </div>

      {/* REASONING */}
      <div className="ai-section ai-box">
        <h3>Reasoning</h3>
        <p>{result.reasoning}</p>
      </div>

      {/* IMPROVEMENT PLAN */}
      {result.improvement_plan?.length > 0 && (
        <div className="ai-section ai-box">
          <h3>
            Improvement Plan
          </h3>
          <ul>
            {result.improvement_plan.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
