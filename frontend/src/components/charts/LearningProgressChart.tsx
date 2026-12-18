import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function LearningProgressChart({
  phases,
}: {
  phases: {
    phase: string;
    full_phase: string;
    completed: number;
    total: number;
    percentage: number;
  }[];
}) {
  return (
    <div className="h-60 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={phases} margin={{ top: 8, right: 12, left: -16, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
          <XAxis
            dataKey="phase"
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
            labelFormatter={(_, payload) =>
              (payload?.[0]?.payload as { full_phase?: string } | undefined)?.full_phase || ""
            }
            formatter={(val, _name, item) => {
              const payload = item?.payload as { completed?: number; total?: number } | undefined;
              return [
                `${val}% (${payload?.completed ?? 0}/${payload?.total ?? 0} tasks)`,
                "Completion",
              ];
            }}
          />
          <Bar dataKey="percentage" radius={[6, 6, 0, 0]} barSize={28}>
            {phases.map((entry, idx) => (
              <Cell
                key={idx}
                fill={entry.percentage >= 100 ? "#10B981" : entry.percentage > 0 ? "#2563EB" : "#CBD5E1"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
