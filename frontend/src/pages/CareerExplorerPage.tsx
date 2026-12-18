import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Briefcase,
  CheckCircle2,
  Compass,
  FolderGit2,
  MessageSquareCode,
  Search,
  Sparkles,
  Wrench,
} from "lucide-react";
import { api } from "../services/api";
import type { CareerRoleDetail } from "../types";
import { Card } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Modal } from "../components/ui/Modal";

export function CareerExplorerPage() {
  const [careers, setCareers] = useState<CareerRoleDetail[]>([]);
  const [hasAssessment, setHasAssessment] = useState(false);
  const [search, setSearch] = useState("");
  const [demandFilter, setDemandFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [selectedCareer, setSelectedCareer] = useState<CareerRoleDetail | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(true);
      api
        .getCareers({ search, demand: demandFilter })
        .then((res) => {
          setCareers(res.careers);
          setHasAssessment(res.has_assessment);
        })
        .finally(() => setLoading(false));
    }, 180);
    return () => clearTimeout(timer);
  }, [search, demandFilter]);

  return (
    <div className="space-y-6">
      {/* Search & Filters */}
      <Card className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search career roles, skills, or tools (e.g. Python, React, SQL, AWS)..."
            className="w-full pl-10 pr-4 py-2.5 text-sm rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/30"
          />
        </div>
        <select
          value={demandFilter}
          onChange={(e) => setDemandFilter(e.target.value)}
          className="px-3.5 py-2.5 text-sm font-medium rounded-xl border border-slate-200 bg-white"
        >
          <option value="all">All Demand Levels</option>
          <option value="very high">Very High Demand</option>
          <option value="high">High Demand</option>
        </select>
      </Card>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="h-56 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      ) : careers.length === 0 ? (
        <Card className="text-center py-12">
          <Compass className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          <p className="text-sm font-semibold text-slate-700">No matching career roles found</p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {careers.map((role) => (
            <Card
              key={role.id}
              className="flex flex-col justify-between hover:border-blue-300/80 hover:shadow-md transition"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <h3 className="text-base font-bold text-slate-900">{role.title}</h3>
                  <Badge tone={role.demand_level === "Very High" ? "violet" : "blue"}>
                    {role.demand_level} Demand
                  </Badge>
                </div>

                {hasAssessment && role.compatibility_score !== null && (
                  <div className="mt-2.5 flex items-center gap-2">
                    <Badge tone="emerald" className="font-mono-num">
                      {role.compatibility_score}% Compatibility
                    </Badge>
                    <span className="text-[11px] text-slate-500 font-mono-num">
                      {role.prediction_confidence}% ML Conf.
                    </span>
                  </div>
                )}

                <p className="mt-3 text-xs text-slate-600 leading-relaxed line-clamp-3">
                  {role.overview}
                </p>

                <div className="mt-4">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                    Core Skills
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {role.required_technical_skills.slice(0, 5).map((s) => (
                      <span
                        key={s.name}
                        className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-[11px] font-medium"
                      >
                        {s.name}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between gap-2">
                <span className="text-[11px] font-medium text-slate-500 truncate">
                  {role.avg_entry_salary_range}
                </span>
                <button
                  type="button"
                  onClick={() => setSelectedCareer(role)}
                  className="px-3.5 py-1.5 rounded-xl bg-[#0A132C] text-white text-xs font-semibold hover:bg-blue-700 transition shrink-0"
                >
                  Explore Role
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Detail Modal */}
      <Modal
        open={Boolean(selectedCareer)}
        onClose={() => setSelectedCareer(null)}
        title={selectedCareer?.title || ""}
        subtitle={
          selectedCareer
            ? `${selectedCareer.demand_level} Demand • Entry Compensation: ${selectedCareer.avg_entry_salary_range}`
            : ""
        }
      >
        {selectedCareer && (
          <div className="space-y-6 text-sm">
            <p className="text-slate-600 leading-relaxed">{selectedCareer.overview}</p>

            {selectedCareer.compatibility_score !== null && (
              <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="text-xs font-bold text-blue-900 flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-blue-600" />
                    Your Compatibility: {selectedCareer.compatibility_score}% (ML Confidence:{" "}
                    {selectedCareer.prediction_confidence}%)
                  </p>
                  <p className="text-xs text-blue-800 mt-1">{selectedCareer.explanation}</p>
                </div>
                <div className="flex gap-2 shrink-0">
                  <Link
                    to={`/skill-gap?role=${encodeURIComponent(selectedCareer.title)}`}
                    className="px-3 py-1.5 rounded-lg bg-white border border-blue-200 text-xs font-semibold text-blue-700"
                  >
                    Skill Gap
                  </Link>
                  <Link
                    to={`/roadmap?role=${encodeURIComponent(selectedCareer.title)}`}
                    className="px-3 py-1.5 rounded-lg bg-blue-600 text-white text-xs font-semibold"
                  >
                    Roadmap
                  </Link>
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-blue-600" />
                  Required Technical Skills
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {selectedCareer.required_technical_skills.map((s) => (
                    <Badge key={s.name} tone="blue">
                      {s.name} (Lvl {s.target_proficiency})
                    </Badge>
                  ))}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
                  <Wrench className="w-4 h-4 text-violet-600" />
                  Common Tools & Technologies
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {selectedCareer.common_tools.map((tool) => (
                    <Badge key={tool} tone="slate">
                      {tool}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>

            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                Required Soft Skills
              </h4>
              <div className="flex flex-wrap gap-1.5">
                {selectedCareer.required_soft_skills.map((ss) => (
                  <Badge key={ss} tone="violet">
                    {ss}
                  </Badge>
                ))}
              </div>
            </div>

            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
                <Briefcase className="w-4 h-4 text-slate-600" />
                Typical Responsibilities
              </h4>
              <ul className="space-y-1.5 text-xs text-slate-700 list-disc pl-5">
                {selectedCareer.responsibilities.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
                  <FolderGit2 className="w-4 h-4 text-emerald-600" />
                  Suggested Portfolio Projects
                </h4>
                <ul className="space-y-1.5 text-xs text-slate-700 list-disc pl-5">
                  {selectedCareer.suggested_projects.map((p, i) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
                  <MessageSquareCode className="w-4 h-4 text-amber-600" />
                  Interview Preparation Topics
                </h4>
                <ul className="space-y-1.5 text-xs text-slate-700 list-disc pl-5">
                  {selectedCareer.interview_topics.map((t, i) => (
                    <li key={i}>{t}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
