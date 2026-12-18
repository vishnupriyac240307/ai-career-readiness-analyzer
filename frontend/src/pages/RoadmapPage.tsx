import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  CheckCircle2,
  Circle,
  Clock,
  ExternalLink,
  RefreshCw,
  Settings2,
  Sparkles,
  Target,
} from "lucide-react";
import { api } from "../services/api";
import type { LearningRoadmap, RoadmapTaskItem } from "../types";
import { Card, SectionHeader } from "../components/ui/Card";
import { Badge, priorityToTone } from "../components/ui/Badge";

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

export function RoadmapPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const roleParam = searchParams.get("role") || "";

  const [roadmaps, setRoadmaps] = useState<LearningRoadmap[]>([]);
  const [predictedRoles, setPredictedRoles] = useState<string[]>([]);
  const [activeRoadmap, setActiveRoadmap] = useState<LearningRoadmap | null>(null);
  const [selectedRole, setSelectedRole] = useState(roleParam);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [goalInput, setGoalInput] = useState("");
  const [weeklyHours, setWeeklyHours] = useState(10);
  const [savingGoal, setSavingGoal] = useState(false);
  const [error, setError] = useState("");

  const loadRoadmaps = async (preferredRole?: string) => {
    setLoading(true);
    try {
      const res = await api.getRoadmaps();
      setRoadmaps(res.roadmaps);
      setPredictedRoles(res.predicted_roles);

      const target = preferredRole || roleParam;
      if (target) {
        const match = res.roadmaps.find((r) => r.role_title === target);
        if (match) {
          setActiveRoadmap(match);
          setSelectedRole(match.role_title);
          setGoalInput(match.learning_goal);
          setWeeklyHours(match.weekly_hours_target);
        } else if (res.predicted_roles.length > 0 || res.roadmaps.length > 0) {
          // Auto-generate roadmap for requested role
          const gen = await api.generateRoadmap({ role_title: target });
          setRoadmaps((prev) => [gen.roadmap, ...prev.filter((r) => r.id !== gen.roadmap.id)]);
          setActiveRoadmap(gen.roadmap);
          setSelectedRole(gen.roadmap.role_title);
          setGoalInput(gen.roadmap.learning_goal);
          setWeeklyHours(gen.roadmap.weekly_hours_target);
        }
      } else if (res.roadmaps.length > 0) {
        const first = res.roadmaps[0];
        setActiveRoadmap(first);
        setSelectedRole(first.role_title);
        setGoalInput(first.learning_goal);
        setWeeklyHours(first.weekly_hours_target);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load roadmaps");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRoadmaps(roleParam);
  }, [roleParam]);

  const handleSelectOrGenerateRole = async (role: string, regenerate = false) => {
    setSelectedRole(role);
    setSearchParams({ role });
    setError("");

    const existing = roadmaps.find((r) => r.role_title === role);
    if (existing && !regenerate) {
      setActiveRoadmap(existing);
      setGoalInput(existing.learning_goal);
      setWeeklyHours(existing.weekly_hours_target);
      return;
    }

    setGenerating(true);
    try {
      const res = await api.generateRoadmap({
        role_title: role,
        regenerate,
      });
      setRoadmaps((prev) => [res.roadmap, ...prev.filter((r) => r.id !== res.roadmap.id)]);
      setActiveRoadmap(res.roadmap);
      setGoalInput(res.roadmap.learning_goal);
      setWeeklyHours(res.roadmap.weekly_hours_target);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate roadmap");
    } finally {
      setGenerating(false);
    }
  };

  const toggleTask = async (task: RoadmapTaskItem) => {
    try {
      const res = await api.updateRoadmapProgress({
        task_id: task.id,
        is_completed: !task.is_completed,
      });
      setActiveRoadmap(res.roadmap);
      setRoadmaps((prev) => prev.map((r) => (r.id === res.roadmap.id ? res.roadmap : r)));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update task");
    }
  };

  const handleSaveGoal = async () => {
    if (!activeRoadmap) return;
    setSavingGoal(true);
    try {
      const res = await api.updateRoadmapProgress({
        roadmap_id: activeRoadmap.id,
        learning_goal: goalInput,
        weekly_hours_target: Number(weeklyHours),
      });
      setActiveRoadmap(res.roadmap);
      setRoadmaps((prev) => prev.map((r) => (r.id === res.roadmap.id ? res.roadmap : r)));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save goal");
    } finally {
      setSavingGoal(false);
    }
  };

  const tasksByPhase = useMemo(() => {
    if (!activeRoadmap) return [];
    const map = new Map<string, { phase: string; phaseNumber: number; tasks: RoadmapTaskItem[] }>();
    for (const t of activeRoadmap.tasks) {
      if (!map.has(t.phase)) {
        map.set(t.phase, { phase: t.phase, phaseNumber: t.phase_number, tasks: [] });
      }
      map.get(t.phase)!.tasks.push(t);
    }
    return Array.from(map.values()).sort((a, b) => a.phaseNumber - b.phaseNumber);
  }, [activeRoadmap]);

  const weeklyProgressSummary = useMemo(() => {
    if (!activeRoadmap) return [];
    const weeks = new Map<number, { week: number; total: number; done: number }>();
    for (const t of activeRoadmap.tasks) {
      const w = t.week_number || 1;
      if (!weeks.has(w)) weeks.set(w, { week: w, total: 0, done: 0 });
      const entry = weeks.get(w)!;
      entry.total += 1;
      if (t.is_completed) entry.done += 1;
    }
    return Array.from(weeks.values()).sort((a, b) => a.week - b.week);
  }, [activeRoadmap]);

  if (loading) {
    return <div className="h-96 rounded-2xl bg-slate-200/70 animate-pulse" />;
  }

  if (!activeRoadmap && roadmaps.length === 0) {
    return (
      <Card className="text-center py-12">
        <Sparkles className="w-8 h-8 text-blue-600 mx-auto mb-3" />
        <h3 className="text-lg font-bold text-slate-900">No learning roadmap yet</h3>
        <p className="text-sm text-slate-500 mt-1">
          Complete your Career Readiness Assessment to generate a personalized 5-phase learning roadmap.
        </p>
        <Link
          to="/assessment"
          className="inline-block mt-4 px-5 py-2.5 rounded-xl bg-[#0A132C] text-white text-sm font-semibold"
        >
          Start Assessment
        </Link>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {error && (
        <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs font-medium text-rose-700">
          {error}
        </div>
      )}

      {/* Role Switcher & Progress Header */}
      <Card className="bg-gradient-to-r from-[#070D1F] to-[#111C3D] text-white border-slate-800">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-wider text-blue-300">
              5-Phase Personalized Learning Roadmap
            </span>
            <h2 className="text-xl sm:text-2xl font-bold mt-1">
              {activeRoadmap?.role_title || selectedRole}
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 mt-1">
              {activeRoadmap?.completed_tasks ?? 0} of {activeRoadmap?.total_tasks ?? 0} milestones completed
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <select
              value={selectedRole}
              onChange={(e) => handleSelectOrGenerateRole(e.target.value)}
              className="px-3.5 py-2 rounded-xl bg-white/10 border border-white/15 text-sm font-medium text-white focus:outline-none"
            >
              {predictedRoles.length > 0 && (
                <optgroup label="Top Recommended Roles" className="text-slate-900">
                  {predictedRoles.map((r) => (
                    <option key={r} value={r}>
                      ★ {r}
                    </option>
                  ))}
                </optgroup>
              )}
              <optgroup label="All Career Tracks" className="text-slate-900">
                {ALL_ROLES.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </optgroup>
            </select>

            <button
              type="button"
              disabled={generating}
              onClick={() => handleSelectOrGenerateRole(selectedRole, true)}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-xs font-semibold text-white border border-white/10 transition disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${generating ? "animate-spin" : ""}`} />
              Refresh Plan
            </button>
          </div>
        </div>

        {/* Overall Progress Bar */}
        <div className="mt-5">
          <div className="flex justify-between text-xs mb-1.5">
            <span className="text-slate-300">Overall Roadmap Completion</span>
            <span className="font-mono-num font-bold text-white">
              {activeRoadmap?.completion_percentage ?? 0}%
            </span>
          </div>
          <div className="w-full h-2.5 bg-white/10 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-blue-400 to-violet-400 rounded-full transition-all duration-500"
              style={{ width: `${activeRoadmap?.completion_percentage ?? 0}%` }}
            />
          </div>
        </div>
      </Card>

      {/* Learning Goal & Weekly Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-7">
          <SectionHeader
            title="Learning Goal & Weekly Pace"
            subtitle="Customize your target outcome and weekly study hours"
          />
          <div className="grid grid-cols-1 sm:grid-cols-12 gap-3 items-end">
            <div className="sm:col-span-7">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Personal Learning Goal
              </label>
              <div className="relative">
                <Target className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={goalInput}
                  onChange={(e) => setGoalInput(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-slate-200"
                />
              </div>
            </div>
            <div className="sm:col-span-3">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Hrs / Week
              </label>
              <input
                type="number"
                min={2}
                max={60}
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value))}
                className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 font-mono-num"
              />
            </div>
            <div className="sm:col-span-2">
              <button
                type="button"
                disabled={savingGoal}
                onClick={handleSaveGoal}
                className="w-full inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl bg-[#0A132C] text-white text-xs font-semibold hover:bg-blue-700 transition"
              >
                <Settings2 className="w-3.5 h-3.5" />
                {savingGoal ? "..." : "Save"}
              </button>
            </div>
          </div>
        </Card>

        <Card className="lg:col-span-5">
          <SectionHeader
            title="Weekly Schedule Progress"
            subtitle="Milestones completed by target week"
          />
          <div className="flex flex-wrap gap-2">
            {weeklyProgressSummary.map((w) => {
              const allDone = w.done === w.total;
              return (
                <div
                  key={w.week}
                  className={`px-3 py-2 rounded-xl border text-xs ${
                    allDone
                      ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                      : w.done > 0
                        ? "bg-blue-50 border-blue-200 text-blue-800"
                        : "bg-slate-50 border-slate-200 text-slate-600"
                  }`}
                >
                  <span className="font-bold block">Week {w.week}</span>
                  <span className="font-mono-num">
                    {w.done}/{w.total} done
                  </span>
                </div>
              );
            })}
          </div>
        </Card>
      </div>

      {/* 5 Phases Checklist */}
      <div className="space-y-5">
        {tasksByPhase.map((group) => {
          const doneCount = group.tasks.filter((t) => t.is_completed).length;
          return (
            <Card key={group.phase}>
              <div className="flex flex-wrap items-center justify-between gap-2 pb-4 mb-4 border-b border-slate-100">
                <div className="flex items-center gap-2.5">
                  <span className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-600 to-violet-600 text-white text-xs font-bold flex items-center justify-center font-mono-num">
                    {group.phaseNumber}
                  </span>
                  <h3 className="text-base font-bold text-slate-900">{group.phase}</h3>
                </div>
                <Badge tone={doneCount === group.tasks.length ? "emerald" : "blue"} className="font-mono-num">
                  {doneCount} / {group.tasks.length} Completed
                </Badge>
              </div>

              <div className="space-y-3">
                {group.tasks.map((task) => (
                  <div
                    key={task.id}
                    className={`p-4 rounded-xl border transition flex flex-col sm:flex-row sm:items-start justify-between gap-4 ${
                      task.is_completed
                        ? "bg-emerald-50/40 border-emerald-200/70"
                        : "bg-slate-50/60 border-slate-200/80 hover:bg-white"
                    }`}
                  >
                    <div className="flex items-start gap-3 flex-1">
                      <button
                        type="button"
                        onClick={() => toggleTask(task)}
                        className="mt-0.5 text-slate-400 hover:text-blue-600 transition shrink-0"
                        aria-label={`Mark ${task.topic} completed`}
                      >
                        {task.is_completed ? (
                          <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                        ) : (
                          <Circle className="w-5 h-5" />
                        )}
                      </button>

                      <div className="space-y-1.5">
                        <div className="flex flex-wrap items-center gap-2">
                          <h4
                            className={`text-sm font-bold ${
                              task.is_completed ? "line-through text-slate-500" : "text-slate-900"
                            }`}
                          >
                            {task.topic}
                          </h4>
                          <Badge tone={priorityToTone(task.priority)}>{task.priority}</Badge>
                          <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-500">
                            <Clock className="w-3 h-3" /> {task.estimated_duration} • Week {task.week_number}
                          </span>
                        </div>
                        <p className="text-xs text-slate-600 leading-relaxed">{task.description}</p>
                        {task.resources && task.resources.length > 0 && (
                          <div className="flex flex-wrap gap-2 pt-1">
                            {task.resources.map((res, idx) => (
                              <a
                                key={idx}
                                href={res.url}
                                target="_blank"
                                rel="noreferrer"
                                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-slate-200 text-xs font-medium text-blue-700 hover:border-blue-300 transition"
                              >
                                {res.title}
                                <ExternalLink className="w-3 h-3" />
                              </a>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
