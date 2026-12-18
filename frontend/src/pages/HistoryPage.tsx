import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ArrowDownRight, ArrowUpRight, CheckCircle2, History, Map } from "lucide-react";
import { api } from "../services/api";
import type { AssessmentHistoryItem, LearningRoadmap } from "../types";
import { Card, SectionHeader } from "../components/ui/Card";
import { Badge, levelToTone } from "../components/ui/Badge";

export function HistoryPage() {
  const [history, setHistory] = useState<AssessmentHistoryItem[]>([]);
  const [roadmaps, setRoadmaps] = useState<LearningRoadmap[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getHistory()
      .then((res) => {
        setHistory(res.history);
        setRoadmaps(res.roadmaps);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="h-96 rounded-2xl bg-slate-200/70 animate-pulse" />;
  }

  const chartData = [...history]
    .reverse()
    .map((item, idx) => ({
      label: `#${idx + 1} (${new Date(item.created_at).toLocaleDateString(undefined, {
        month: "short",
        day: "numeric",
      })})`,
      score: item.readiness_score,
      topMatch: item.top_match_percentage,
    }));

  const latest = history[0];
  const previous = history[1];

  return (
    <div className="space-y-6">
      {history.length === 0 ? (
        <Card className="text-center py-12">
          <History className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          <h3 className="text-lg font-bold text-slate-900">No assessment history yet</h3>
          <p className="text-sm text-slate-500 mt-1">
            Each completed assessment is stored here so you can measure readiness growth over time.
          </p>
          <Link
            to="/assessment"
            className="inline-block mt-4 px-5 py-2.5 rounded-xl bg-[#0A132C] text-white text-sm font-semibold"
          >
            Take First Assessment
          </Link>
        </Card>
      ) : (
        <>
          {/* Timeline Chart & Comparison */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <Card className="lg:col-span-8">
              <SectionHeader
                title="Career Readiness Progression Over Time"
                subtitle="Readiness score and top role match across historical assessments"
              />
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData} margin={{ top: 10, right: 16, left: -16, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                    <XAxis dataKey="label" tick={{ fill: "#475569", fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fill: "#64748B", fontSize: 11 }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0A132C",
                        borderColor: "#1E293B",
                        borderRadius: "12px",
                        color: "#F8FAFC",
                        fontSize: "12px",
                      }}
                    />
                    <Line
                      type="monotone"
                      dataKey="score"
                      name="Readiness Score"
                      stroke="#2563EB"
                      strokeWidth={3}
                      dot={{ r: 5, fill: "#2563EB" }}
                    />
                    <Line
                      type="monotone"
                      dataKey="topMatch"
                      name="Top Role Match %"
                      stroke="#7C3AED"
                      strokeWidth={2}
                      dot={{ r: 4, fill: "#7C3AED" }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="lg:col-span-4">
              <SectionHeader
                title="Latest vs Previous Comparison"
                subtitle="Score movement across your most recent runs"
              />
              {latest && previous ? (
                <div className="space-y-3">
                  <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
                    <div>
                      <p className="text-xs text-slate-500">Overall Readiness Delta</p>
                      <p className="text-2xl font-extrabold text-slate-900 font-mono-num">
                        {latest.readiness_score}{" "}
                        <span className="text-xs font-normal text-slate-400">
                          (was {previous.readiness_score})
                        </span>
                      </p>
                    </div>
                    <Badge
                      tone={(latest.score_delta || 0) >= 0 ? "emerald" : "rose"}
                      className="font-mono-num"
                    >
                      {(latest.score_delta || 0) >= 0 ? (
                        <ArrowUpRight className="w-3.5 h-3.5" />
                      ) : (
                        <ArrowDownRight className="w-3.5 h-3.5" />
                      )}
                      {(latest.score_delta || 0) >= 0 ? "+" : ""}
                      {latest.score_delta}
                    </Badge>
                  </div>

                  <div className="space-y-2 text-xs">
                    {Object.entries(latest.category_scores).map(([cat, val]) => {
                      const prevVal = (previous.category_scores as unknown as Record<string, number>)[cat] ?? 0;
                      const diff = Math.round((val - prevVal) * 10) / 10;
                      return (
                        <div key={cat} className="flex items-center justify-between py-1 border-b border-slate-100">
                          <span className="capitalize text-slate-600">{cat.replace("_", " ")}</span>
                          <span className="font-mono-num font-semibold text-slate-900">
                            {val}{" "}
                            <span className={diff >= 0 ? "text-emerald-600" : "text-rose-600"}>
                              ({diff >= 0 ? "+" : ""}
                              {diff})
                            </span>
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-500 leading-relaxed">
                  You have 1 recorded assessment so far. Run another assessment after completing roadmap tasks to compare your growth!
                </p>
              )}
            </Card>
          </div>

          {/* Assessment History Records */}
          <Card>
            <SectionHeader
              title="Assessment Snapshot Archive"
              subtitle="Historical readiness scores, predicted top roles, and remaining skill gaps"
            />
            <div className="space-y-3">
              {history.map((item) => (
                <div
                  key={item.id}
                  className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 flex flex-col md:flex-row md:items-center justify-between gap-4"
                >
                  <div className="space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold text-slate-900">
                        {new Date(item.created_at).toLocaleString(undefined, {
                          dateStyle: "medium",
                          timeStyle: "short",
                        })}
                      </span>
                      <Badge tone={levelToTone(item.readiness_level)} className="font-mono-num">
                        {item.readiness_score}/100 • {item.readiness_level}
                      </Badge>
                      {item.score_delta !== undefined && item.score_delta !== 0 && (
                        <Badge tone={item.score_delta > 0 ? "emerald" : "rose"} className="font-mono-num">
                          {item.score_delta > 0 ? "+" : ""}
                          {item.score_delta} pts
                        </Badge>
                      )}
                    </div>
                    <p className="text-xs text-slate-600">
                      Top Role: <strong>{item.top_predicted_role}</strong> ({item.top_match_percentage}% match) • Missing core skills: {item.missing_skills_count}
                    </p>
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {item.top_predictions_snapshot.map((p) => (
                        <span
                          key={p.role_title}
                          className="px-2 py-0.5 rounded-md bg-white border border-slate-200 text-[11px] text-slate-600 font-mono-num"
                        >
                          {p.role_title} ({p.match_percentage}%)
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Saved & Completed Roadmaps */}
          <Card>
            <SectionHeader
              title="Learning Roadmaps History"
              subtitle="Track progress across your generated role-specific roadmaps"
            />
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {roadmaps.map((rm) => (
                <div
                  key={rm.id}
                  className="p-4 rounded-xl border border-slate-200 bg-white flex flex-col justify-between gap-3"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="text-sm font-bold text-slate-900">{rm.role_title}</h4>
                      {rm.completion_percentage >= 100 ? (
                        <Badge tone="emerald">
                          <CheckCircle2 className="w-3 h-3" /> Completed
                        </Badge>
                      ) : (
                        <Badge tone="blue" className="font-mono-num">
                          {rm.completion_percentage}%
                        </Badge>
                      )}
                    </div>
                    <p className="text-xs text-slate-500 mt-1">{rm.learning_goal}</p>
                  </div>
                  <div>
                    <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden mb-2">
                      <div
                        className="h-full bg-gradient-to-r from-blue-600 to-violet-600"
                        style={{ width: `${rm.completion_percentage}%` }}
                      />
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-500 font-mono-num">
                        {rm.completed_tasks}/{rm.total_tasks} tasks
                      </span>
                      <Link
                        to={`/roadmap?role=${encodeURIComponent(rm.role_title)}`}
                        className="inline-flex items-center gap-1 font-semibold text-blue-600 hover:underline"
                      >
                        <Map className="w-3.5 h-3.5" /> Open
                      </Link>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </>
      )}
    </div>
  );
}
