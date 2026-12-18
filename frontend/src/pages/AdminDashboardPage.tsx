import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Activity, Award, ClipboardCheck, ShieldCheck, Users } from "lucide-react";
import { api } from "../services/api";
import type { AdminAnalyticsResponse } from "../types";
import { Card, SectionHeader } from "../components/ui/Card";
import { Badge, levelToTone, priorityToTone } from "../components/ui/Badge";

export function AdminDashboardPage() {
  const [data, setData] = useState<AdminAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getAdminAnalytics()
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="h-96 rounded-2xl bg-slate-200/70 animate-pulse" />;
  }

  if (error || !data) {
    return (
      <Card>
        <p className="text-sm text-rose-600 font-medium">{error || "Unable to load admin analytics"}</p>
      </Card>
    );
  }

  const { summary } = data;

  return (
    <div className="space-y-6">
      <div className="rounded-2xl bg-gradient-to-r from-[#070D1F] to-[#1A1446] text-white p-6 border border-slate-800 flex items-center justify-between">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-violet-300 mb-1">
            <ShieldCheck className="w-4 h-4" /> Platform Administration
          </div>
          <h2 className="text-xl sm:text-2xl font-bold">Campus Career Readiness Analytics</h2>
          <p className="text-xs sm:text-sm text-slate-300 mt-0.5">
            Real-time cohort readiness distribution, role trends, and recurring skill gaps
          </p>
        </div>
      </div>

      {/* Summary KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card padding="sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Registered Students</span>
            <Users className="w-4 h-4 text-blue-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900 font-mono-num mt-2">
            {summary.total_students}
          </p>
        </Card>
        <Card padding="sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Assessments Completed</span>
            <ClipboardCheck className="w-4 h-4 text-violet-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900 font-mono-num mt-2">
            {summary.total_assessments_completed}
          </p>
        </Card>
        <Card padding="sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Average Readiness Score</span>
            <Award className="w-4 h-4 text-emerald-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900 font-mono-num mt-2">
            {summary.average_readiness_score}{" "}
            <span className="text-xs font-normal text-slate-400">/ 100</span>
          </p>
        </Card>
        <Card padding="sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Active Learning Roadmaps</span>
            <Activity className="w-4 h-4 text-amber-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900 font-mono-num mt-2">
            {summary.active_roadmaps}
          </p>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-6">
          <SectionHeader
            title="Most Recommended Career Roles"
            subtitle="Top #1 role predictions across completed student assessments"
          />
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.most_recommended_roles}
                margin={{ top: 8, right: 12, left: -16, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="role_title" tick={{ fill: "#475569", fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fill: "#64748B", fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0A132C",
                    borderColor: "#1E293B",
                    borderRadius: "12px",
                    color: "#F8FAFC",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="count" name="Students Matched" fill="#2563EB" radius={[6, 6, 0, 0]} barSize={28} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="lg:col-span-6">
          <SectionHeader
            title="Readiness Level Distribution"
            subtitle="Cohort breakdown across readiness tiers"
          />
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.readiness_distribution}
                margin={{ top: 8, right: 12, left: -16, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="level" tick={{ fill: "#475569", fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fill: "#64748B", fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0A132C",
                    borderColor: "#1E293B",
                    borderRadius: "12px",
                    color: "#F8FAFC",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="count" name="Assessments" fill="#7C3AED" radius={[6, 6, 0, 0]} barSize={28} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Common Skill Gaps */}
      <Card>
        <SectionHeader
          title="Most Common Skill Gaps Across Students"
          subtitle="Skills most frequently flagged as missing or needing improvement"
        />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {data.most_common_skill_gaps.map((g) => (
            <div
              key={g.skill_name}
              className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/70 flex flex-col justify-between gap-2"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm font-bold text-slate-900 truncate">{g.skill_name}</span>
                <span className="text-xs font-mono-num font-bold text-blue-700">{g.occurrences}</span>
              </div>
              <Badge tone={priorityToTone(g.priority)}>{g.priority}</Badge>
            </div>
          ))}
        </div>
      </Card>

      {/* Student Activity Table */}
      <Card>
        <SectionHeader
          title="Student Activity Overview"
          subtitle="Latest readiness score, predicted career path, and roadmap completion per student"
        />
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                <th className="py-3 pr-4">Student</th>
                <th className="py-3 px-4">College & Dept</th>
                <th className="py-3 px-4">Assessments</th>
                <th className="py-3 px-4">Readiness Score</th>
                <th className="py-3 px-4">Top Recommended Role</th>
                <th className="py-3 pl-4">Roadmap Progress</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm">
              {data.student_activity.map((st) => (
                <tr key={st.id} className="hover:bg-slate-50/70">
                  <td className="py-3.5 pr-4">
                    <p className="font-semibold text-slate-900">{st.full_name}</p>
                    <p className="text-xs text-slate-500">{st.email}</p>
                  </td>
                  <td className="py-3.5 px-4 text-xs text-slate-600">
                    <p className="font-medium text-slate-800">{st.college_name}</p>
                    <p>{st.department}</p>
                  </td>
                  <td className="py-3.5 px-4 font-mono-num text-xs text-slate-700">
                    {st.assessments_count}
                  </td>
                  <td className="py-3.5 px-4">
                    {st.latest_readiness_score !== null ? (
                      <Badge tone={levelToTone(st.readiness_level)} className="font-mono-num">
                        {st.latest_readiness_score} • {st.readiness_level}
                      </Badge>
                    ) : (
                      <Badge tone="slate">Pending</Badge>
                    )}
                  </td>
                  <td className="py-3.5 px-4 text-xs font-semibold text-slate-800">
                    {st.top_recommended_role}
                  </td>
                  <td className="py-3.5 pl-4">
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-blue-600 rounded-full"
                          style={{ width: `${st.roadmap_progress}%` }}
                        />
                      </div>
                      <span className="text-xs font-mono-num text-slate-600">
                        {st.roadmap_progress}%
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
