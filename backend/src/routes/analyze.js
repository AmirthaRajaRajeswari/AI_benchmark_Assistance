const express = require("express");
const cors = require("cors");

const compareRoute = require("./routes/compare");
const analyzeRoute = require("./routes/analyze");

const app = express();

app.use(cors());
app.use(express.json());

app.use("/api/compare", compareRoute);
app.use("/api/analyze", analyzeRoute);

const PORT = 3001;
app.listen(PORT, () =>
  console.log(`Backend running on http://localhost:${PORT}`)
);
