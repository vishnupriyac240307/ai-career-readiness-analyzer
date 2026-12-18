import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  Calendar,
  CheckCircle2,
  ClipboardCheck,
  Compass,
  Sparkles,
  Target,
  TrendingUp,
  Zap,
} from "lucide-react";
import { api } from "../services/api";
import type { DashboardOverview } from "../types";
import { Card, SectionHeader } from "../components/ui/Card";
import { Badge, levelToTone, priorityToTone } from "../components/ui/Badge";
import { ReadinessGauge } from "../components/charts/ReadinessGauge";
import { SkillsRadarChart } from "../components/charts/SkillsRadarChart";
import { CareerComparisonBar } from "../components/charts/CareerComparisonBar";
import { SkillGapChart } from "../components/charts/SkillGapChart";
import { LearningProgressChart } from "../components/charts/LearningProgressChart";

const CATEGORY_LABELS: Record<string, { label: string; weight: string }> = {
  technical_skills: { label: "Technical Skills", weight: "35%" },
  academic_performance: { label: "Academic Performance", weight: "15%" },
  projects: { label: "Projects", weight: "15%" },
  internships: { label: "Internships", weight: "10%" },
  certifications: { label: "Certifications", weight: "10%" },
  soft_skills: { label: "Soft Skills", weight: "15%" },
};

export function DashboardPage() {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getDashboardOverview()
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-32 rounded-2xl bg-slate-200/70 animate-pulse" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <Card>
        <p className="text-sm text-rose-600 font-medium">{error}</p>
      </Card>
    );
  }

  if (!data || !data.has_assessment) {
    return (
      <div className="max-w-3xl mx-auto py-8">
        <Card className="bg-gradient-to-br from-[#0A132C] to-[#13224A] text-white border-slate-800 p-8 sm:p-10">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/20 text-blue-300 text-xs font-semibold mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            Ready to analyze your profile
          </div>
          <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
            Welcome, {data?.student.full_name}
          </h2>
          <p className="text-slate-300 text-sm sm:text-base mt-2 max-w-xl">
            Complete the 6-step Career Readiness Assessment to unlock your ML-powered Top-5 career recommendations, readiness score, skill gap breakdown, and personalized learning roadmap.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/assessment"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-500 to-violet-600 text-white text-sm font-semibold hover:opacity-95 transition shadow-lg shadow-blue-600/25"
            >
              <ClipboardCheck className="w-4 h-4" />
              {data?.has_draft ? "Resume Saved Assessment" : "Start Assessment"}
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/careers"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/10 text-white text-sm font-medium hover:bg-white/15 transition"
            >
              <Compass className="w-4 h-4" />
              Explore Career Roles
            </Link>
          </div>
        </Card>
      </div>
    );
  }

  const { overview, student } = data;
  const formattedDate = overview.latest_analysis_date
    ? new Date(overview.latest_analysis_date).toLocaleDateString(undefined, {
        month: "short",
        day: "numeric",
        year: "numeric",
      })
    : "—";

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="space-y-6"
    >
      {/* Hero Banner */}
      <div className="rounded-2xl bg-gradient-to-r from-[#070D1F] via-[#0E1938] to-[#171E4A] text-white p-6 sm:p-7 border border-slate-800 shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 text-xs text-blue-300 font-medium mb-1.5">
            <span>{student.college_name || "Student Workspace"}</span>
            <span>•</span>
            <span>
              {student.degree} {student.department}
            </span>
          </div>
          <h2 className="text-xl sm:text-2xl font-bold tracking-tight">
            Welcome back, {student.full_name}
          </h2>
          <p className="text-xs sm:text-sm text-slate-300 mt-1">
            Latest AI career readiness analysis completed on{" "}
            <span className="text-white font-medium">{formattedDate}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {data.has_draft && (
            <Link
              to="/assessment"
              className="px-3.5 py-2 rounded-xl bg-amber-500/20 border border-amber-400/30 text-amber-200 text-xs font-semibold hover:bg-amber-500/30 transition"
            >
              Resume Draft Assessment
            </Link>
          )}
          <Link
            to="/roadmap"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-white text-slate-900 text-xs sm:text-sm font-semibold hover:bg-slate-100 transition"
          >
            Continue Roadmap
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
        <Card padding="sm" className="flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Career Readiness</span>
            <TrendingUp className="w-4 h-4 text-blue-600" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-slate-900 font-mono-num">
              {overview.readiness_score}
            </span>
            <span className="text-xs text-slate-400">/ 100</span>
          </div>
          <div className="mt-2">
            <Badge tone={levelToTone(overview.readiness_level)}>{overview.readiness_level}</Badge>
          </div>
        </Card>

        <Card padding="sm" className="flex flex-col justify-between sm:col-span-2 xl:col-span-1">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Top Career Match</span>
            <Award className="w-4 h-4 text-violet-600" />
          </div>
          <div className="mt-2">
            <p className="text-base font-bold text-slate-900 truncate">
              {overview.top_recommended_career?.role_title || "—"}
            </p>
            <p className="text-xs text-slate-500 mt-0.5 font-mono-num">
              {overview.top_recommended_career?.match_percentage ?? 0}% match •{" "}
              {overview.top_recommended_career?.prediction_confidence ?? 0}% conf.
            </p>
          </div>
        </Card>

        <Card padding="sm" className="flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Skill Completion</span>
            <Target className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-2xl font-extrabold text-slate-900 font-mono-num">
              {overview.overall_skill_completion}%
            </span>
          </div>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="h-full bg-emerald-500 rounded-full"
              style={{ width: `${Math.min(100, overview.overall_skill_completion)}%` }}
            />
          </div>
        </Card>

        <Card padding="sm" className="flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Roadmap Progress</span>
            <Zap className="w-4 h-4 text-blue-600" />
          </div>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-2xl font-extrabold text-slate-900 font-mono-num">
              {overview.roadmap_progress}%
            </span>
          </div>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-blue-600 to-violet-600 rounded-full"
              style={{ width: `${Math.min(100, overview.roadmap_progress)}%` }}
            />
          </div>
        </Card>

        <Card padding="sm" className="flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500">Latest Analysis</span>
            <Calendar className="w-4 h-4 text-slate-500" />
          </div>
          <div className="mt-2">
            <p className="text-base font-bold text-slate-900">{formattedDate}</p>
            <Link to="/history" className="text-xs font-medium text-blue-600 hover:underline">
              View history →
            </Link>
          </div>
        </Card>
      </div>

      {/* Row 1 Charts: Readiness Gauge + Category Breakdown + Skills Radar */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-4">
          <SectionHeader
            title="Career Readiness Gauge"
            subtitle="Weighted composite score across 6 pillars"
          />
          <ReadinessGauge
            score={overview.readiness_score}
            level={overview.readiness_level}
          />
          <div className="mt-4 pt-4 border-t border-slate-100 space-y-2">
            {data.category_scores &&
              Object.entries(data.category_scores).map(([key, val]) => {
                const meta = CATEGORY_LABELS[key] || { label: key, weight: "" };
                return (
                  <div key={key} className="text-xs">
                    <div className="flex justify-between mb-1">
                      <span className="font-medium text-slate-700">
                        {meta.label}{" "}
                        <span className="text-slate-400">({meta.weight})</span>
                      </span>
                      <span className="font-semibold text-slate-900 font-mono-num">
                        {val}/100
                      </span>
                    </div>
                    <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-blue-600 to-violet-600 rounded-full"
                        style={{ width: `${Math.min(100, val)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
          </div>
        </Card>

        <Card className="lg:col-span-4">
          <SectionHeader
            title="Technical Skills Radar"
            subtitle="Proficiency distribution across 6 technical domains"
          />
          <SkillsRadarChart data={data.radar_data || []} />
          <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
            <div className="p-2.5 rounded-xl bg-emerald-50/70 border border-emerald-100">
              <p className="font-semibold text-emerald-900 mb-1">Key Strengths</p>
              <ul className="space-y-1 text-emerald-800">
                {(data.strengths || []).slice(0, 2).map((s, idx) => (
                  <li key={idx} className="truncate" title={s}>
                    • {s}
                  </li>
                ))}
              </ul>
            </div>
            <div className="p-2.5 rounded-xl bg-amber-50/70 border border-amber-100">
              <p className="font-semibold text-amber-900 mb-1">Focus Areas</p>
              <ul className="space-y-1 text-amber-800">
                {(data.areas_for_improvement || []).slice(0, 2).map((s, idx) => (
                  <li key={idx} className="truncate" title={s}>
                    • {s}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </Card>

        <Card className="lg:col-span-4">
          <SectionHeader
            title="Career Role Comparison"
            subtitle="Skill Match % vs Calibrated ML Confidence %"
          />
          <CareerComparisonBar predictions={data.top_predictions || []} />
          <p className="mt-2 text-[11px] text-slate-500 leading-relaxed">
            <strong>Skill Match</strong> reflects weighted competency alignment against role requirements;{" "}
            <strong>ML Confidence</strong> is the calibrated classifier probability across all 12 roles.
          </p>
        </Card>
      </div>

      {/* Row 2 Charts: Skill Gap Visualization + Learning Progress Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-7">
          <SectionHeader
            title={`Skill Gap Breakdown — ${overview.top_recommended_career?.role_title || ""}`}
            subtitle="Current proficiency vs target requirement (1–5 scale)"
            action={
              <Link
                to="/skill-gap"
                className="text-xs font-semibold text-blue-600 hover:text-blue-700"
              >
                Full Analysis →
              </Link>
            }
          />
          <SkillGapChart gaps={data.skill_gap_breakdown || []} />
        </Card>

        <Card className="lg:col-span-5">
          <SectionHeader
            title="Learning Roadmap Progress"
            subtitle="Task completion across 5 structured phases"
            action={
              <Link
                to="/roadmap"
                className="text-xs font-semibold text-blue-600 hover:text-blue-700"
              >
                Open Roadmap →
              </Link>
            }
          />
          <LearningProgressChart phases={data.learning_phase_progress || []} />
          {data.active_roadmap && (
            <div className="mt-3 p-3 rounded-xl bg-slate-50 border border-slate-200/70 flex items-center justify-between text-xs">
              <div>
                <p className="font-semibold text-slate-800">{data.active_roadmap.role_title} Track</p>
                <p className="text-slate-500">{data.active_roadmap.learning_goal}</p>
              </div>
              <Badge tone="blue" className="font-mono-num">
                {data.active_roadmap.completed_tasks}/{data.active_roadmap.total_tasks} tasks
              </Badge>
            </div>
          )}
        </Card>
      </div>

      {/* Top 5 Recommended Career Roles */}
      <Card>
        <SectionHeader
          title="Top 5 AI-Recommended Career Roles"
          subtitle="Explainable ranking combining Scikit-learn calibrated classification and skill-weighted competency scoring"
        />
        <div className="space-y-3">
          {(data.top_predictions || []).map((pred) => (
            <div
              key={pred.role_title}
              className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 hover:bg-white transition flex flex-col lg:flex-row lg:items-center justify-between gap-4"
            >
              <div className="space-y-1.5 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="w-6 h-6 rounded-lg bg-[#0A132C] text-white text-xs font-bold flex items-center justify-center font-mono-num">
                    #{pred.rank}
                  </span>
                  <h4 className="text-sm sm:text-base font-bold text-slate-900">
                    {pred.role_title}
                  </h4>
                  <Badge tone="blue" className="font-mono-num">
                    {pred.match_percentage}% Match
                  </Badge>
                  <Badge tone="violet" className="font-mono-num">
                    {pred.prediction_confidence}% ML Confidence
                  </Badge>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">{pred.explanation}</p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {pred.existing_skills.map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200/70 text-[11px] font-medium"
                    >
                      ✓ {s}
                    </span>
                  ))}
                  {pred.missing_skills.map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded-md bg-rose-50 text-rose-700 border border-rose-200/70 text-[11px] font-medium"
                    >
                      + {s}
                    </span>
                  ))}
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <Link
                  to={`/skill-gap?role=${encodeURIComponent(pred.role_title)}`}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
                >
                  Skill Gaps
                </Link>
                <Link
                  to={`/roadmap?role=${encodeURIComponent(pred.role_title)}`}
                  className="px-3 py-1.5 rounded-lg bg-[#0A132C] text-white text-xs font-semibold hover:bg-blue-700 transition"
                >
                  Roadmap
                </Link>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Bottom Grid: Strongest Skills, Critical Gaps, Next Actions, Recent History */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
        <Card>
          <SectionHeader title="Strongest Skills" subtitle="Your highest-rated capabilities" />
          <div className="space-y-2.5">
            {(data.strongest_skills || []).map((skill) => (
              <div
                key={skill.name}
                className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100"
              >
                <div>
                  <p className="text-xs font-semibold text-slate-800">{skill.name}</p>
                  <p className="text-[11px] text-slate-400">{skill.category}</p>
                </div>
                <Badge tone="emerald" className="font-mono-num">
                  {skill.proficiency}/5
                </Badge>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <SectionHeader title="Critical Missing Skills" subtitle="Priority gaps to close next" />
          <div className="space-y-2.5">
            {(data.critical_missing_skills || []).length === 0 ? (
              <p className="text-xs text-emerald-700 bg-emerald-50 p-3 rounded-xl">
                All core skills for your top role meet target proficiency!
              </p>
            ) : (
              (data.critical_missing_skills || []).map((gap) => (
                <div
                  key={gap.skill_name}
                  className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <div className="min-w-0 pr-2">
                    <p className="text-xs font-semibold text-slate-800 truncate">{gap.skill_name}</p>
                    <p className="text-[11px] text-slate-400">
                      {gap.current_proficiency}/5 → {gap.target_proficiency}/5 • {gap.estimated_duration}
                    </p>
                  </div>
                  <Badge tone={priorityToTone(gap.priority)}>{gap.priority.replace(" Priority", "")}</Badge>
                </div>
              ))
            )}
          </div>
        </Card>

        <Card>
          <SectionHeader title="Recommended Actions" subtitle="Highest-impact next steps" />
          <div className="space-y-2.5">
            {(data.recommended_next_actions || []).map((act, i) => (
              <div
                key={i}
                className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 flex items-start gap-2.5"
              >
                {act.type === "skill" ? (
                  <AlertTriangle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
                ) : (
                  <CheckCircle2 className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                )}
                <div>
                  <p className="text-xs font-semibold text-slate-800">{act.title}</p>
                  <p className="text-[11px] text-slate-500 mt-0.5">{act.detail}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <SectionHeader
            title="Recent Assessments"
            subtitle="Score progression snapshot"
            action={
              <Link to="/history" className="text-xs font-semibold text-blue-600">
                All →
              </Link>
            }
          />
          <div className="space-y-2.5">
            {(data.recent_history || []).map((h) => (
              <div
                key={h.id}
                className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 border border-slate-100"
              >
                <div className="min-w-0 pr-2">
                  <p className="text-xs font-semibold text-slate-800 truncate">
                    {h.top_predicted_role}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    {new Date(h.created_at).toLocaleDateString()}
                  </p>
                </div>
                <Badge tone={levelToTone(h.readiness_level)} className="font-mono-num">
                  {h.readiness_score}
                </Badge>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </motion.div>
  );
}
