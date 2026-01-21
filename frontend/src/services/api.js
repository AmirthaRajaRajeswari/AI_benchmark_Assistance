const BASE_URL = "http://localhost:3001/api";

export async function fetchValveComparison(seriesName) {
  const endpoint =
    `${BASE_URL}/compare` +
    `?product_type=valve` +
    `&series=${encodeURIComponent(seriesName)}`;

  try {
    const response = await fetch(endpoint);
    if (!response.ok) throw new Error(`API error: ${response.status}`);

    const data = await response.json();

    return {
      comparison_type: data.comparison_type || "",
      models: Array.isArray(data.models) ? data.models : [],
      recommendation: data.recommendation || "N/A"
    };
  } catch (error) {
    console.error("fetchValveComparison failed:", error);
    return { comparison_type: "", models: [], recommendation: "N/A" };
  }
}

export async function fetchPumpComparison(pumpType) {
  let endpoint = `${BASE_URL}/compare?product_type=pump`;

  if (pumpType) {
    endpoint += `&pump_type=${encodeURIComponent(pumpType)}`;
  }

  try {
    const response = await fetch(endpoint);
    if (!response.ok) throw new Error(`API error: ${response.status}`);

    const data = await response.json();

    return {
      comparison_type: data.comparison_type || "",
      models: Array.isArray(data.models) ? data.models : [],
      recommendation: data.recommendation || "N/A"
    };
  } catch (error) {
    console.error("fetchPumpComparison failed:", error);
    return { comparison_type: "", models: [], recommendation: "N/A" };
  }
}

export async function fetchCompressorComparison(compressorType) {
  let endpoint = `${BASE_URL}/compare?product_type=compressor`;

  if (compressorType) {
    endpoint += `&compressor_type=${encodeURIComponent(compressorType)}`;
  }

  try {
    const response = await fetch(endpoint);
    if (!response.ok) throw new Error(`API error: ${response.status}`);

    const data = await response.json();

    return {
      comparison_type: data.comparison_type || "",
      models: Array.isArray(data.models) ? data.models : [],
      recommendation: data.recommendation || "N/A"
    };
  } catch (error) {
    console.error("fetchCompressorComparison failed:", error);
    return { comparison_type: "", models: [], recommendation: "N/A" };
  }
}
