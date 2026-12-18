import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CareerPredictionItem } from "../../types";

export function CareerComparisonBar({
  predictions,
}: {
  predictions: CareerPredictionItem[];
}) {
  const data = predictions.map((p) => ({
    role: p.role_title.replace(" Developer", " Dev").replace(" Engineer", " Eng"),
    fullRole: p.role_title,
    match: p.match_percentage,
    confidence: p.prediction_confidence,
  }));

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 12, left: -16, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
          <XAxis
            dataKey="role"
            tick={{ fill: "#475569", fontSize: 11 }}
            axisLine={{ stroke: "#E2E8F0" }}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: "#64748B", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0A132C",
              borderColor: "#1E293B",
              borderRadius: "12px",
              color: "#F8FAFC",
              fontSize: "12px",
            }}
            labelFormatter={(_, payload) => payload?.[0]?.payload?.fullRole || ""}
            formatter={(val: number, name: string) => [`${val}%`, name]}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar
            dataKey="match"
            name="Skill Match %"
            fill="#2563EB"
            radius={[6, 6, 0, 0]}
            barSize={20}
          />
          <Bar
            dataKey="confidence"
            name="ML Confidence %"
            fill="#7C3AED"
            radius={[6, 6, 0, 0]}
            barSize={20}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
