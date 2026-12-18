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
import type { SkillGapItem } from "../../types";

export function SkillGapChart({ gaps }: { gaps: SkillGapItem[] }) {
  const data = gaps.map((g) => ({
    skill: g.skill_name,
    current: g.current_proficiency,
    target: g.target_proficiency,
    gap: Math.max(0, g.target_proficiency - g.current_proficiency),
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          layout="vertical"
          margin={{ top: 4, right: 16, left: 24, bottom: 4 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" horizontal={false} />
          <XAxis
            type="number"
            domain={[0, 5]}
            ticks={[0, 1, 2, 3, 4, 5]}
            tick={{ fill: "#64748B", fontSize: 11 }}
          />
          <YAxis
            type="category"
            dataKey="skill"
            width={110}
            tick={{ fill: "#334155", fontSize: 11, fontWeight: 500 }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0A132C",
              borderColor: "#1E293B",
              borderRadius: "12px",
              color: "#F8FAFC",
              fontSize: "12px",
            }}
            formatter={(val: number, name: string) => [`${val} / 5`, name]}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar
            dataKey="current"
            name="Your Proficiency"
            stackId="a"
            fill="#2563EB"
            radius={[0, 0, 0, 0]}
            barSize={14}
          />
          <Bar
            dataKey="gap"
            name="Remaining Gap"
            stackId="a"
            fill="#E2E8F0"
            radius={[0, 6, 6, 0]}
            barSize={14}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
