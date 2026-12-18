import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

export function SkillsRadarChart({
  data,
}: {
  data: { category: string; score: number; skill_count: number }[];
}) {
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="72%" data={data}>
          <PolarGrid stroke="#E2E8F0" />
          <PolarAngleAxis
            dataKey="category"
            tick={{ fill: "#475569", fontSize: 11, fontWeight: 500 }}
          />
          <PolarRadiusAxis
            angle={30}
            domain={[0, 100]}
            tick={{ fill: "#94A3B8", fontSize: 10 }}
          />
          <Radar
            name="Category Proficiency"
            dataKey="score"
            stroke="#2563EB"
            strokeWidth={2}
            fill="#3B82F6"
            fillOpacity={0.22}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0A132C",
              borderColor: "#1E293B",
              borderRadius: "12px",
              color: "#F8FAFC",
              fontSize: "12px",
            }}
            formatter={(value: number) => [`${value}%`, "Proficiency"]}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
