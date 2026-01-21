import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer
} from "recharts";

const extractMaxNumber = (value) => {
  if (!value || value === "-") return 0;
  const nums = value.match(/-?\d+\.?\d*/g);
  if (!nums) return 0;
  return Math.max(...nums.map(Number));
};

function SmallChart({ title, dataKey, data, unit }) {
  return (
    <div className="chart-card">
      <h4 className="chart-title">{title}</h4>

      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
           data={data}
           margin={{ top: 10, right: 10, left: 0, bottom: 50 }}
          >

            <CartesianGrid strokeDasharray="3 3" stroke="#1e3a8a" />
            <XAxis
              dataKey="manufacturer"
              tick={{ fill: "#c7d2fe", fontSize: 12 }}
              interval={0}
            />
            <YAxis tick={{ fill: "#c7d2fe", fontSize: 12 }} />
            <Tooltip
              formatter={(v) => `${v} ${unit}`}
              contentStyle={{
                backgroundColor: "#020617",
                border: "none",
                color: "#e5e7eb"
              }}
            />
            <Bar dataKey={dataKey} fill="#3b82f6" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default function ValveCharts({ models }) {
  if (!models || models.length === 0) return null;

  const chartData = models.map((m) => ({
    manufacturer: m.manufacturer,
    dn: extractMaxNumber(m.dn_range),
    torque: extractMaxNumber(m.torque),
    temperature: extractMaxNumber(m.temperature)
  }));

  return (
    <div style={{ marginTop: 50 }}>
      <h3 style={{ color: "#000000ff", marginBottom: 20 }}>
        Performance Comparison
      </h3>

      <div className="charts-row">
        
        <SmallChart
          title="DN (Max)"
          dataKey="dn"
          data={chartData}
          unit="mm"
        />

        <SmallChart
          title="Torque (Max)"
          dataKey="torque"
          data={chartData}
          unit="Nm"
        />

        <SmallChart
          title="Temperature (Max)"
          dataKey="temperature"
          data={chartData}
          unit="°C"
        />
      </div>
    </div>
  );
}
