import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  ExternalLink,
  Map,
  Sparkles,
} from "lucide-react";
import { api } from "../services/api";
import type { SkillGapResponse } from "../types";
import { Card, SectionHeader } from "../components/ui/Card";
import { Badge, priorityToTone } from "../components/ui/Badge";
import { SkillGapChart } from "../components/charts/SkillGapChart";

const ALL_ROLES = [
  "Data Analyst",
  "Data Scientist",
  "Data Engineer",
  "AI/ML Engineer",
  "Python Developer",
  "Java Developer",
  "Full Stack Developer",
  "Frontend Developer",
  "Backend Developer",
  "Cloud Engineer",
  "Cybersecurity Analyst",
  "Business Analyst",
];

export function SkillGapPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialRole = searchParams.get("role") || "";

  const [data, setData] = useState<SkillGapResponse | null>(null);
  const [selectedRole, setSelectedRole] = useState(initialRole);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchGaps = (role?: string) => {
    setLoading(true);
    api
      .getSkillGap(role || undefined)
      .then((res) => {
        setData(res);
        if (res.selected_role) setSelectedRole(res.selected_role);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchGaps(initialRole);
  }, [initialRole]);

  const handleRoleChange = (role: string) => {
    setSelectedRole(role);
    setSearchParams({ role });
    fetchGaps(role);
  };

  if (loading) {
    return <div className="h-96 rounded-2xl bg-slate-200/70 animate-pulse" />;
  }

  if (error) {
    return (
      <Card>
        <p className="text-sm text-rose-600">{error}</p>
      </Card>
    );
  }

  if (!data || !data.gaps || data.gaps.length === 0) {
    return (
      <Card className="text-center py-12">
        <Sparkles className="w-8 h-8 text-blue-600 mx-auto mb-3" />
        <h3 className="text-lg font-bold text-slate-900">Complete an assessment first</h3>
        <p className="text-sm text-slate-500 mt-1">
          Submit your skills and profile so we can compare your proficiency against target roles.
        </p>
        <Link
          to="/assessment"
          className="inline-block mt-4 px-5 py-2.5 rounded-xl bg-[#0A132C] text-white text-sm font-semibold"
        >
          Go to Assessment
        </Link>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header & Role Selector */}
      <Card className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-slate-900">
            Skill Gap Analysis — {data.role_title}
          </h2>
          <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
            Comparing your rated proficiencies against industry competency targets
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <select
            value={selectedRole}
            onChange={(e) => handleRoleChange(e.target.value)}
            className="px-3.5 py-2 text-sm font-medium rounded-xl border border-slate-200 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500/30"
          >
            {(data.predicted_roles || []).length > 0 && (
              <optgroup label="Your Top Predicted Roles">
                {(data.predicted_roles || []).map((r) => (
                  <option key={r} value={r}>
                    ★ {r}
                  </option>
                ))}
              </optgroup>
            )}
            <optgroup label="All Career Roles">
              {ALL_ROLES.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </optgroup>
          </select>

          <Link
            to={`/roadmap?role=${encodeURIComponent(data.role_title)}`}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 text-white text-xs sm:text-sm font-semibold hover:opacity-95 transition"
          >
            <Map className="w-4 h-4" />
            Generate Roadmap
          </Link>
        </div>
      </Card>

      {/* Summary Pills + Interactive Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-5 space-y-5">
          <SectionHeader
            title="Competency Summary"
            subtitle="Matched vs developing vs missing skills"
          />

          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-emerald-700 mb-2">
              Existing Skills ({data.existing_skills.length})
            </p>
            <div className="flex flex-wrap gap-1.5">
              {data.existing_skills.length === 0 ? (
                <span className="text-xs text-slate-400">None meeting baseline yet</span>
              ) : (
                data.existing_skills.map((s) => (
                  <Badge key={s} tone="emerald">
                    <CheckCircle2 className="w-3 h-3" /> {s}
                  </Badge>
                ))
              )}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-amber-700 mb-2">
              Needs Improvement ({data.needs_improvement_skills.length})
            </p>
            <div className="flex flex-wrap gap-1.5">
              {data.needs_improvement_skills.length === 0 ? (
                <span className="text-xs text-slate-400">No partial gaps</span>
              ) : (
                data.needs_improvement_skills.map((s) => (
                  <Badge key={s} tone="amber">
                    {s}
                  </Badge>
                ))
              )}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-rose-700 mb-2">
              Missing Skills ({data.missing_skills.length})
            </p>
            <div className="flex flex-wrap gap-1.5">
              {data.missing_skills.length === 0 ? (
                <span className="text-xs text-emerald-700 font-medium">
                  Zero missing skills for this role!
                </span>
              ) : (
                data.missing_skills.map((s) => (
                  <Badge key={s} tone="rose">
                    <AlertCircle className="w-3 h-3" /> {s}
                  </Badge>
                ))
              )}
            </div>
          </div>
        </Card>

        <Card className="lg:col-span-7">
          <SectionHeader
            title="Interactive Skill-Gap Visualization"
            subtitle="Your current proficiency vs target requirement per skill"
          />
          <SkillGapChart gaps={data.gaps} />
        </Card>
      </div>

      {/* Detailed Actionable Table */}
      <Card>
        <SectionHeader
          title="Prioritized Skill Gap Matrix & Free Learning Resources"
          subtitle="Structured by urgency, estimated study duration, and curated resources"
        />
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                <th className="py-3 pr-4">Skill</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Proficiency</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Est. Duration</th>
                <th className="py-3 pl-4">Recommended Resources</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm">
              {data.gaps.map((g) => (
                <tr key={g.skill_name} className="hover:bg-slate-50/70 transition">
                  <td className="py-3.5 pr-4 font-semibold text-slate-900">{g.skill_name}</td>
                  <td className="py-3.5 px-4">
                    <Badge
                      tone={
                        g.status === "existing"
                          ? "emerald"
                          : g.status === "needs_improvement"
                            ? "amber"
                            : "rose"
                      }
                    >
                      {g.status === "existing"
                        ? "Target Met"
                        : g.status === "needs_improvement"
                          ? "Developing"
                          : "Missing"}
                    </Badge>
                  </td>
                  <td className="py-3.5 px-4 font-mono-num text-xs text-slate-700">
                    {g.current_proficiency} / {g.target_proficiency}
                  </td>
                  <td className="py-3.5 px-4">
                    <Badge tone={priorityToTone(g.priority)}>{g.priority}</Badge>
                  </td>
                  <td className="py-3.5 px-4 text-xs text-slate-600">
                    <span className="inline-flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5 text-slate-400" />
                      {g.estimated_duration}
                    </span>
                  </td>
                  <td className="py-3.5 pl-4">
                    <div className="flex flex-wrap gap-2">
                      {g.recommended_resources.map((res, idx) => (
                        <a
                          key={idx}
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-blue-50 text-xs font-medium text-blue-700 transition"
                        >
                          {res.title}
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      ))}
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
