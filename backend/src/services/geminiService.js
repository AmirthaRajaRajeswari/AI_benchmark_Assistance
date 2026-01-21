const { GoogleGenAI } = require("@google/genai");

const GEMINI_API_KEY = "AIzaSyCA3POvdO_vr0Jj9RX_qvhuuaSmTRVPysw";
const ai = new GoogleGenAI({ apiKey: GEMINI_API_KEY });

function cleanMarkdown(text) {
  return text
    .replace(/```json\s*/gi, "")
    .replace(/```/g, "")
    .trim();
}
function extractJSON(text) {
  const match = text.match(/\{[\s\S]*\}/);
  if (!match) {
    throw new Error("No JSON object found in Gemini response");
  }
  return match[0];
}

function normalizeBestModel(bestModel) {
  if (!bestModel) return "N/A";

  if (typeof bestModel === "string") return bestModel;

  if (typeof bestModel === "object") {
    return [bestModel.manufacturer].filter(Boolean).join(" - ");
  }

  return "N/A";
}

function stripMarkdown(text = "") {
  return text
    .replace(/\*\*(.*?)\*\*/g, "$1")   
    .replace(/\*(.*?)\*/g, "$1")      
    .replace(/`(.*?)`/g, "$1")         
    .replace(/#+\s?/g, "")             
    .trim();
}

async function getGeminiRecommendation({
  product_type = "valve",
  models
}) {
  try {
    let productName = "Floating Ball Valve";
    let engineerRole = "valve design engineer";

    if (product_type === "pump") {
      productName = "Horizontal Centrifugal Pump";
      engineerRole = "pump design engineer";
    }

    if (product_type === "compressor") {
      productName = "Industrial Air Compressor";
      engineerRole = "compressor design engineer";
    }

    const prompt = `
You are a senior ${engineerRole}.

Compare these ${productName} models:
${JSON.stringify(models, null, 2)}

TASKS:
1. Identify the BEST overall model for industrial use.
2. Explain WHY it is the best based on performance, efficiency, reliability, and applicability.
3. Suggest a roadmap to design an EVEN BETTER ${productName.toLowerCase()}.

STYLE RULES (MANDATORY):
- Write reasoning as short, professional engineering paragraphs.
- DO NOT use numbered lists, bullet points, or section numbering.
- Keep the tone neutral, concise, and narrative.
- Avoid any extra formatting or markdown.

Respond ONLY in VALID JSON using this EXACT structure:

{
  "best_model": {
    "manufacturer": "string"
  },
  "reasoning": "string",
  "improvement_plan": [
    "string",
    "string",
    "string"
  ]
}
`;

    const response = await ai.models.generateContent({
      model: "gemini-2.5-flash",
      contents: prompt,
      config: { temperature: 0.2 }
    });

    const rawText =
      response.text ||
      response.output_text ||
      response.candidates?.[0]?.content?.parts?.[0]?.text;

    if (!rawText) throw new Error("Empty Gemini response");

    const cleanedText = cleanMarkdown(rawText);
    const jsonText = extractJSON(cleanedText);

    let parsed = {};
    try {
      parsed = JSON.parse(jsonText);
    } catch (err) {
      console.error("JSON parse failed:", err.message);
    }

    return {
      best_model: normalizeBestModel(parsed.best_model),
      reasoning: stripMarkdown(parsed.reasoning),
      improvement_plan: Array.isArray(parsed.improvement_plan)
        ? parsed.improvement_plan.map(stripMarkdown)
        : []
    };

  } catch (err) {
    console.error("Gemini API call failed:", err.message);
    return {
      best_model: "N/A",
      reasoning: "N/A",
      improvement_plan: []
    };
  }
}

module.exports = { getGeminiRecommendation };
