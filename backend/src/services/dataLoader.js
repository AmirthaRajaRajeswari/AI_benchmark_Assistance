const xlsx = require("xlsx");
const path = require("path");

const VALVE_DATA_FILE = path.join(__dirname, "../../data/floating_ball_valve.xlsx");

const PUMP_DATA_FILE = path.join(__dirname, "../../data/pumps.xlsx");

const COMPRESSOR_DATA_FILE = path.join(__dirname, "../../data/compressors.xlsx");

function loadValveData() {
  const workbook = xlsx.readFile(VALVE_DATA_FILE);
  const sheet = workbook.Sheets[workbook.SheetNames[0]];
  return xlsx.utils.sheet_to_json(sheet, { defval: "" });
}

function loadPumpData() {
  const workbook = xlsx.readFile(PUMP_DATA_FILE);
  const sheet = workbook.Sheets[workbook.SheetNames[0]];
  return xlsx.utils.sheet_to_json(sheet, { defval: "" });
}

function loadCompressorData() {
  const workbook = xlsx.readFile(COMPRESSOR_DATA_FILE);
  const sheet = workbook.Sheets[workbook.SheetNames[0]];
  return xlsx.utils.sheet_to_json(sheet, { defval: "" });
}

module.exports = {
  loadValveData,
  loadPumpData,
  loadCompressorData
};
