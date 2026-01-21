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

            {/* X Axis now uses MANUFACTURER */}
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

export default function PumpCharts({ models }) {
  if (!models || models.length === 0) return null;

  const chartData = models.map((m) => ({
    manufacturer: m.manufacturer || "Unknown",
    flow: extractMaxNumber(m.flow_range_m3h),
    head: extractMaxNumber(m.head_range_m),
    power: extractMaxNumber(m.power_range_kw),
    npsh: extractMaxNumber(m.npsh_m)
  }));

  return (
    <div style={{ marginTop: 50 }}>
      <h3 style={{ color: "#000000ff", marginBottom: 20 }}>
        Pump Performance Comparison
      </h3>

      <div className="charts-row">
        <SmallChart
          title="Flow (Max)"
          dataKey="flow"
          data={chartData}
          unit="m³/h"
        />

        <SmallChart
          title="Head (Max)"
          dataKey="head"
          data={chartData}
          unit="m"
        />

        <SmallChart
          title="NPSH (Max)"
          dataKey="npsh"
          data={chartData}
          unit="m"
        />
      </div>
    </div>
  );
}
