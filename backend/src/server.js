require("dotenv").config();

const express = require("express");
const cors = require("cors");

const compareRoute = require("./routes/compare.js");

const app = express();
app.use(cors());
app.use(express.json());

app.use("/api/compare", compareRoute);

const PORT = 3001;
app.listen(PORT, () =>
  console.log(`Backend running on http://localhost:${PORT}`)
);
