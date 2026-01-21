const express = require("express");
const router = express.Router();

const {
  loadValveData,
  loadPumpData,
  loadCompressorData
} = require("../services/dataLoader");

const {
  normalizeValve,
  normalizePump,
  normalizeCompressor
} = require("../utils/normalize");

const { getGeminiRecommendation } = require("../services/geminiService");

router.get("/", async (req, res) => {
  try {
    const { product_type, series, compressor_type } = req.query;
    let normalized = [];

    if (product_type === "valve") {
      const rawValveData = loadValveData();

      let valveModels = rawValveData.map(normalizeValve);

      if (series) {
        valveModels = valveModels.filter(v =>
          v.series &&
          v.series.toLowerCase().includes(series.toLowerCase())
        );
      }

      normalized = valveModels;
    }

    if (product_type === "pump") {
      const { pump_type } = req.query;

      let pumpModels = loadPumpData().map(normalizePump);

      if (pump_type) {
        pumpModels = pumpModels.filter(p =>
          p.orientation &&
          p.orientation.toLowerCase().includes(pump_type.toLowerCase())
        );
      }

      normalized = pumpModels;
    }

    if (product_type === "compressor") {
      let compressorModels = loadCompressorData()
        .map(normalizeCompressor)
        .filter(Boolean); 

      if (compressor_type) {
        compressorModels = compressorModels.filter(c =>
          c.compressor_type &&
          c.compressor_type
            .toLowerCase()
            .includes(compressor_type.toLowerCase())
        );
      }

      normalized = compressorModels;
    }

    const recommendation = await getGeminiRecommendation({
      product_type,
      models: normalized
    });

    res.json({
      comparison_type: product_type,
      count: normalized.length,
      models: normalized,
      recommendation
    });

  } catch (err) {
    console.error("Error in /compare:", err);
    res.status(500).json({ error: "Internal server error" });
  }
});

module.exports = router;
