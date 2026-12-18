import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import {
  ArrowLeft,
  ArrowRight,
  Award,
  Briefcase,
  CheckCircle2,
  Code2,
  FolderGit2,
  GraduationCap,
  HeartHandshake,
  Plus,
  Save,
  Sparkles,
  Target,
  Trash2,
} from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import type {
  CertificationItem,
  InternshipItem,
  ProjectItem,
  SkillItem,
  SoftSkillItem,
} from "../types";
import { Card } from "../components/ui/Card";

const STEPS = [
  { id: 1, title: "Academic Profile", icon: GraduationCap },
  { id: 2, title: "Technical Skills", icon: Code2 },
  { id: 3, title: "Projects", icon: FolderGit2 },
  { id: 4, title: "Internships & Certs", icon: Briefcase },
  { id: 5, title: "Soft Skills", icon: HeartHandshake },
  { id: 6, title: "Career Interests", icon: Target },
];

const CORE_CATEGORIES = [
  "Programming",
  "Web Development",
  "Database",
  "Data Analytics",
  "AI/ML",
  "Cloud & DevOps",
  "Engineering & Security",
];

const DEFAULT_SOFT_SKILLS = [
  "Communication",
  "Problem-solving",
  "Critical thinking",
  "Teamwork",
  "Leadership",
  "Adaptability",
  "Time management",
];

const CAREER_INTEREST_OPTIONS = [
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

export function AssessmentPage() {
  const { profile, refreshUser } = useAuth();
  const navigate = useNavigate();

  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(true);
  const [savingDraft, setSavingDraft] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [notice, setNotice] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const [catalogSkills, setCatalogSkills] = useState<
    { name: string; category: string; is_custom: boolean }[]
  >([]);

  // Step 1
  const [degree, setDegree] = useState("B.Tech");
  const [department, setDepartment] = useState("Computer Science");
  const [currentYear, setCurrentYear] = useState(3);
  const [graduationYear, setGraduationYear] = useState(2027);
  const [cgpa, setCgpa] = useState(8.0);
  const [academicPerformance, setAcademicPerformance] = useState("First Class");

  // Step 2
  const [selectedSkills, setSelectedSkills] = useState<SkillItem[]>([]);
  const [customSkillName, setCustomSkillName] = useState("");
  const [customSkillCategory, setCustomSkillCategory] = useState("Programming");
  const [customSkillProf, setCustomSkillProf] = useState(3);

  // Step 3
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [projectTechInputs, setProjectTechInputs] = useState<Record<number, string>>({});

  // Step 4
  const [hasInternship, setHasInternship] = useState(false);
  const [internships, setInternships] = useState<InternshipItem[]>([]);
  const [certifications, setCertifications] = useState<CertificationItem[]>([]);

  // Step 5
  const [softSkills, setSoftSkills] = useState<SoftSkillItem[]>(
    DEFAULT_SOFT_SKILLS.map((name) => ({ name, rating: 3 }))
  );

  // Step 6
  const [careerInterests, setCareerInterests] = useState<string[]>([]);

  useEffect(() => {
    api
      .getAssessment()
      .then((res) => {
        setCatalogSkills(res.catalog.skills || []);
        const source = res.draft_assessment || res.latest_assessment;
        if (source) {
          if (res.draft_assessment) {
            setStep(res.draft_assessment.current_step || 1);
          }
          setDegree(source.degree || profile?.degree || "B.Tech");
          setDepartment(source.department || profile?.department || "Computer Science");
          setCurrentYear(source.current_year || profile?.current_year || 3);
          setGraduationYear(source.graduation_year || profile?.graduation_year || 2027);
          setCgpa(source.cgpa ?? profile?.cgpa ?? 8.0);
          setAcademicPerformance(source.academic_performance || "First Class");
          setSelectedSkills(source.skills || []);
          setProjects(source.projects || []);
          const techInputs: Record<number, string> = {};
          (source.projects || []).forEach((p, idx) => {
            techInputs[idx] = (p.technologies || []).join(", ");
          });
          setProjectTechInputs(techInputs);

          const validInterns = (source.internships || []).filter((i) => i.company_name);
          setHasInternship(validInterns.length > 0);
          setInternships(validInterns);
          setCertifications(source.certifications || []);

          if (source.soft_skills && source.soft_skills.length > 0) {
            const byName = new Map(source.soft_skills.map((ss) => [ss.name, ss.rating]));
            setSoftSkills(
              DEFAULT_SOFT_SKILLS.map((name) => ({
                name,
                rating: byName.get(name) ?? 3,
              }))
            );
          }
          setCareerInterests(source.career_interests || []);
        } else if (profile) {
          setDegree(profile.degree || "B.Tech");
          setDepartment(profile.department || "Computer Science");
          setCurrentYear(profile.current_year || 3);
          setGraduationYear(profile.graduation_year || 2027);
          if (profile.cgpa) setCgpa(profile.cgpa);
          if (profile.academic_performance) setAcademicPerformance(profile.academic_performance);
          setCareerInterests(profile.career_interests || []);
        }
      })
      .catch((err) => setNotice({ type: "error", text: err.message }))
      .finally(() => setLoading(false));
  }, [profile]);

  const groupedCatalog = useMemo(() => {
    const groups: Record<string, { name: string; category: string }[]> = {};
    for (const cat of CORE_CATEGORIES) {
      groups[cat] = [];
    }
    for (const s of catalogSkills) {
      if (!groups[s.category]) groups[s.category] = [];
      groups[s.category].push(s);
    }
    return groups;
  }, [catalogSkills]);

  const getSkillProficiency = (name: string) =>
    selectedSkills.find((s) => s.name.toLowerCase() === name.toLowerCase())?.proficiency || 0;

  const setSkillRating = (name: string, category: string, proficiency: number, isCustom = false) => {
    setSelectedSkills((prev) => {
      const idx = prev.findIndex((s) => s.name.toLowerCase() === name.toLowerCase());
      if (idx >= 0) {
        if (prev[idx].proficiency === proficiency) {
          return prev.filter((_, i) => i !== idx);
        }
        const copy = [...prev];
        copy[idx] = { ...copy[idx], proficiency };
        return copy;
      }
      return [...prev, { name, category, proficiency, is_custom: isCustom }];
    });
  };

  const addCustomSkill = () => {
    const clean = customSkillName.trim();
    if (!clean) return;
    setSkillRating(clean, customSkillCategory, customSkillProf, true);
    if (!catalogSkills.some((s) => s.name.toLowerCase() === clean.toLowerCase())) {
      setCatalogSkills((prev) => [...prev, { name: clean, category: customSkillCategory, is_custom: true }]);
    }
    setCustomSkillName("");
  };

  const addProject = () => {
    const nextIdx = projects.length;
    setProjects((prev) => [
      ...prev,
      {
        title: "",
        description: "",
        technologies: [],
        complexity: "Intermediate",
        completion_status: "Completed",
        github_url: "",
        live_demo_url: "",
      },
    ]);
    setProjectTechInputs((prev) => ({ ...prev, [nextIdx]: "" }));
  };

  const updateProject = (idx: number, field: keyof ProjectItem, val: unknown) => {
    setProjects((prev) => {
      const copy = [...prev];
      copy[idx] = { ...copy[idx], [field]: val };
      return copy;
    });
  };

  const removeProject = (idx: number) => {
    setProjects((prev) => prev.filter((_, i) => i !== idx));
  };

  const buildPayload = (isDraft: boolean) => ({
    is_draft: isDraft,
    current_step: step,
    degree,
    department,
    current_year: Number(currentYear),
    graduation_year: Number(graduationYear),
    cgpa: Number(cgpa),
    academic_performance: academicPerformance,
    skills: selectedSkills,
    projects: projects
      .map((p, idx) => ({
        ...p,
        technologies: (projectTechInputs[idx] ?? p.technologies.join(", "))
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean),
      }))
      .filter((p) => p.title.trim().length > 0),
    internships: hasInternship
      ? internships.filter((i) => i.company_name.trim().length > 0)
      : [],
    certifications: certifications.filter((c) => c.title.trim().length > 0),
    soft_skills: softSkills,
    career_interests: careerInterests,
  });

  const handleSaveDraft = async () => {
    setNotice(null);
    setSavingDraft(true);
    try {
      await api.submitAssessment(buildPayload(true));
      setNotice({ type: "success", text: `Progress saved at Step ${step} of 6.` });
    } catch (err) {
      setNotice({ type: "error", text: err instanceof Error ? err.message : "Failed to save progress" });
    } finally {
      setSavingDraft(false);
    }
  };

  const handleSubmitFinal = async () => {
    if (selectedSkills.length === 0) {
      setNotice({
        type: "error",
        text: "Please rate at least one technical skill in Step 2 before running AI Career Analysis.",
      });
      setStep(2);
      return;
    }
    setNotice(null);
    setSubmitting(true);
    try {
      await api.submitAssessment(buildPayload(false));
      await refreshUser();
      navigate("/dashboard");
    } catch (err) {
      setNotice({ type: "error", text: err instanceof Error ? err.message : "Analysis failed" });
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <div className="h-96 rounded-2xl bg-slate-200/70 animate-pulse" />;
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Stepper Header */}
      <Card padding="sm" className="bg-[#0A132C] border-slate-800 text-white">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 px-2 pt-1 pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-lg font-bold tracking-tight">Career Readiness Assessment</h2>
            <p className="text-xs text-slate-400">
              Step {step} of 6 • Your inputs feed our calibrated Scikit-learn model and skill-gap engine
            </p>
          </div>
          <button
            type="button"
            onClick={handleSaveDraft}
            disabled={savingDraft}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/15 text-xs font-semibold text-white border border-white/10 transition disabled:opacity-50"
          >
            <Save className="w-3.5 h-3.5 text-blue-300" />
            {savingDraft ? "Saving..." : "Save Progress"}
          </button>
        </div>

        {/* Progress Bar */}
        <div className="px-2 pt-4">
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-2">
            {STEPS.map((s) => {
              const Icon = s.icon;
              const active = step === s.id;
              const done = step > s.id;
              return (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setStep(s.id)}
                  className={`flex flex-col items-center gap-1.5 p-2.5 rounded-xl border text-center transition ${
                    active
                      ? "bg-blue-600/20 border-blue-500 text-white"
                      : done
                        ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                        : "bg-white/5 border-white/5 text-slate-400 hover:text-slate-200"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span className="text-[11px] font-medium leading-tight">{s.title}</span>
                </button>
              );
            })}
          </div>
        </div>
      </Card>

      {notice && (
        <div
          className={`p-3.5 rounded-xl border text-xs sm:text-sm font-medium ${
            notice.type === "success"
              ? "bg-emerald-50 border-emerald-200 text-emerald-800"
              : "bg-rose-50 border-rose-200 text-rose-800"
          }`}
        >
          {notice.text}
        </div>
      )}

      {/* Step Content */}
      <Card>
        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ opacity: 0, x: 8 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -8 }}
            transition={{ duration: 0.16 }}
          >
            {step === 1 && (
              <div className="space-y-5">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Step 1: Academic Profile</h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Academic performance accounts for 15% of your Career Readiness Score.
                  </p>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Degree</label>
                    <select
                      value={degree}
                      onChange={(e) => setDegree(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 bg-white"
                    >
                      <option value="B.Tech">B.Tech</option>
                      <option value="B.E.">B.E.</option>
                      <option value="B.Sc">B.Sc</option>
                      <option value="BCA">BCA</option>
                      <option value="M.Tech">M.Tech</option>
                      <option value="MCA">MCA</option>
                      <option value="M.Sc">M.Sc</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Department</label>
                    <input
                      type="text"
                      value={department}
                      onChange={(e) => setDepartment(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Current Year</label>
                    <select
                      value={currentYear}
                      onChange={(e) => setCurrentYear(Number(e.target.value))}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 bg-white"
                    >
                      <option value={1}>1st Year</option>
                      <option value={2}>2nd Year</option>
                      <option value={3}>3rd Year</option>
                      <option value={4}>4th Year</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Graduation Year</label>
                    <input
                      type="number"
                      min={2024}
                      max={2035}
                      value={graduationYear}
                      onChange={(e) => setGraduationYear(Number(e.target.value))}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">
                      CGPA (out of 10.0 or 4.0)
                    </label>
                    <input
                      type="number"
                      step="0.05"
                      min={0}
                      max={10}
                      value={cgpa}
                      onChange={(e) => setCgpa(Number(e.target.value))}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 font-mono-num"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">
                      Academic Performance Tier
                    </label>
                    <select
                      value={academicPerformance}
                      onChange={(e) => setAcademicPerformance(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 bg-white"
                    >
                      <option value="First Class with Distinction">First Class with Distinction</option>
                      <option value="Distinction">Distinction</option>
                      <option value="First Class">First Class</option>
                      <option value="Second Class">Second Class</option>
                      <option value="Average">Average</option>
                    </select>
                  </div>
                </div>
              </div>
            )}

            {step === 2 && (
              <div className="space-y-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">
                      Step 2: Technical Skills & Proficiency (1–5)
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Click a proficiency rating (1 = Beginner, 5 = Expert). Click again to deselect. ({selectedSkills.length} selected)
                    </p>
                  </div>
                </div>

                {/* Custom Skill Adder */}
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 flex flex-col sm:flex-row gap-2.5 items-end">
                  <div className="flex-1 w-full">
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                      Add Custom Skill
                    </label>
                    <input
                      type="text"
                      value={customSkillName}
                      onChange={(e) => setCustomSkillName(e.target.value)}
                      placeholder="e.g. FastAPI, GraphQL, Terraform, Snowflake"
                      className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                    />
                  </div>
                  <div className="w-full sm:w-44">
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Category</label>
                    <select
                      value={customSkillCategory}
                      onChange={(e) => setCustomSkillCategory(e.target.value)}
                      className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                    >
                      {CORE_CATEGORIES.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                      <option value="Custom">Custom</option>
                    </select>
                  </div>
                  <div className="w-full sm:w-28">
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Level</label>
                    <select
                      value={customSkillProf}
                      onChange={(e) => setCustomSkillProf(Number(e.target.value))}
                      className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                    >
                      {[1, 2, 3, 4, 5].map((n) => (
                        <option key={n} value={n}>
                          {n} / 5
                        </option>
                      ))}
                    </select>
                  </div>
                  <button
                    type="button"
                    onClick={addCustomSkill}
                    className="inline-flex items-center gap-1 px-4 py-2 rounded-xl bg-[#0A132C] text-white text-xs font-semibold hover:bg-blue-700 transition shrink-0"
                  >
                    <Plus className="w-4 h-4" />
                    Add
                  </button>
                </div>

                {/* Categorized Skills Grid */}
                <div className="space-y-5">
                  {Object.entries(groupedCatalog).map(([category, skills]) => {
                    if (!skills.length) return null;
                    return (
                      <div key={category}>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5">
                          {category}
                        </h4>
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                          {skills.map((skill) => {
                            const rating = getSkillProficiency(skill.name);
                            return (
                              <div
                                key={skill.name}
                                className={`flex items-center justify-between p-2.5 rounded-xl border transition ${
                                  rating > 0
                                    ? "bg-blue-50/70 border-blue-200"
                                    : "bg-white border-slate-200/80 hover:border-slate-300"
                                }`}
                              >
                                <span className="text-xs font-semibold text-slate-800 truncate pr-2">
                                  {skill.name}
                                </span>
                                <div className="flex items-center gap-1 shrink-0">
                                  {[1, 2, 3, 4, 5].map((num) => (
                                    <button
                                      key={num}
                                      type="button"
                                      onClick={() => setSkillRating(skill.name, category, num)}
                                      className={`w-6 h-6 rounded-md text-[11px] font-bold font-mono-num transition ${
                                        rating >= num
                                          ? "bg-blue-600 text-white"
                                          : "bg-slate-100 text-slate-500 hover:bg-slate-200"
                                      }`}
                                      title={`Rate ${skill.name} ${num}/5`}
                                    >
                                      {num}
                                    </button>
                                  ))}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="space-y-5">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">Step 3: Hands-On Projects</h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Include academic capstones, hackathons, or personal repositories.
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={addProject}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-[#0A132C] text-white text-xs font-semibold hover:bg-blue-700 transition"
                  >
                    <Plus className="w-4 h-4" />
                    Add Project
                  </button>
                </div>

                {projects.length === 0 ? (
                  <div className="p-8 text-center rounded-2xl border border-dashed border-slate-300 bg-slate-50/70">
                    <FolderGit2 className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                    <p className="text-sm font-medium text-slate-700">No projects added yet</p>
                    <p className="text-xs text-slate-500 mt-1">
                      Adding real projects improves both your Readiness Score and ML career accuracy.
                    </p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {projects.map((proj, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-2xl border border-slate-200 bg-slate-50/50 space-y-3"
                      >
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-bold text-slate-700">Project #{idx + 1}</span>
                          <button
                            type="button"
                            onClick={() => removeProject(idx)}
                            className="text-rose-600 hover:text-rose-700 p-1 rounded-lg hover:bg-rose-50"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                          <input
                            type="text"
                            placeholder="Project Title"
                            value={proj.title}
                            onChange={(e) => updateProject(idx, "title", e.target.value)}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          />
                          <input
                            type="text"
                            placeholder="Technologies (comma-separated: React, Flask, SQL)"
                            value={projectTechInputs[idx] ?? proj.technologies.join(", ")}
                            onChange={(e) =>
                              setProjectTechInputs((prev) => ({ ...prev, [idx]: e.target.value }))
                            }
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          />
                          <select
                            value={proj.complexity}
                            onChange={(e) => updateProject(idx, "complexity", e.target.value)}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          >
                            <option value="Beginner">Beginner Complexity</option>
                            <option value="Intermediate">Intermediate Complexity</option>
                            <option value="Advanced">Advanced Complexity</option>
                          </select>
                          <select
                            value={proj.completion_status}
                            onChange={(e) => updateProject(idx, "completion_status", e.target.value)}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          >
                            <option value="Completed">Completed</option>
                            <option value="In Progress">In Progress</option>
                            <option value="Planned">Planned</option>
                          </select>
                          <input
                            type="url"
                            placeholder="GitHub URL (optional)"
                            value={proj.github_url || ""}
                            onChange={(e) => updateProject(idx, "github_url", e.target.value)}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          />
                          <input
                            type="url"
                            placeholder="Live Demo URL (optional)"
                            value={proj.live_demo_url || ""}
                            onChange={(e) => updateProject(idx, "live_demo_url", e.target.value)}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                          />
                        </div>
                        <textarea
                          rows={2}
                          placeholder="Brief description of what you built and the impact/results..."
                          value={proj.description}
                          onChange={(e) => updateProject(idx, "description", e.target.value)}
                          className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 bg-white"
                        />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {step === 4 && (
              <div className="space-y-6">
                {/* Internships */}
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-slate-900">
                        Step 4: Internships & Certifications
                      </h3>
                      <p className="text-xs text-slate-500 mt-0.5">
                        Internships contribute 10% and certifications contribute 10% of Readiness.
                      </p>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-800">
                      Do you have internship experience?
                    </span>
                    <div className="flex gap-2">
                      <button
                        type="button"
                        onClick={() => {
                          setHasInternship(true);
                          if (internships.length === 0) {
                            setInternships([
                              {
                                has_experience: true,
                                company_name: "",
                                duration_months: 2,
                                domain: "",
                                role_title: "",
                              },
                            ]);
                          }
                        }}
                        className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border ${
                          hasInternship
                            ? "bg-blue-600 text-white border-blue-600"
                            : "bg-white text-slate-600 border-slate-200"
                        }`}
                      >
                        Yes
                      </button>
                      <button
                        type="button"
                        onClick={() => setHasInternship(false)}
                        className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border ${
                          !hasInternship
                            ? "bg-[#0A132C] text-white border-[#0A132C]"
                            : "bg-white text-slate-600 border-slate-200"
                        }`}
                      >
                        No Experience Yet
                      </button>
                    </div>
                  </div>

                  {hasInternship && (
                    <div className="space-y-3">
                      {internships.map((intern, idx) => (
                        <div
                          key={idx}
                          className="p-4 rounded-xl border border-slate-200 bg-white grid grid-cols-1 sm:grid-cols-4 gap-3 items-center"
                        >
                          <input
                            type="text"
                            placeholder="Company Name"
                            value={intern.company_name}
                            onChange={(e) => {
                              const copy = [...internships];
                              copy[idx] = { ...copy[idx], company_name: e.target.value };
                              setInternships(copy);
                            }}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200"
                          />
                          <input
                            type="text"
                            placeholder="Internship Domain (e.g. Data Analytics)"
                            value={intern.domain}
                            onChange={(e) => {
                              const copy = [...internships];
                              copy[idx] = { ...copy[idx], domain: e.target.value };
                              setInternships(copy);
                            }}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200"
                          />
                          <input
                            type="number"
                            min={0.5}
                            max={24}
                            step={0.5}
                            placeholder="Months"
                            value={intern.duration_months}
                            onChange={(e) => {
                              const copy = [...internships];
                              copy[idx] = { ...copy[idx], duration_months: Number(e.target.value) };
                              setInternships(copy);
                            }}
                            className="px-3 py-2 text-sm rounded-xl border border-slate-200 font-mono-num"
                          />
                          <div className="flex items-center justify-between gap-2">
                            <input
                              type="text"
                              placeholder="Role Title"
                              value={intern.role_title || ""}
                              onChange={(e) => {
                                const copy = [...internships];
                                copy[idx] = { ...copy[idx], role_title: e.target.value };
                                setInternships(copy);
                              }}
                              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200"
                            />
                            <button
                              type="button"
                              onClick={() =>
                                setInternships((prev) => prev.filter((_, i) => i !== idx))
                              }
                              className="text-rose-600 p-1.5 hover:bg-rose-50 rounded-lg"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </div>
                      ))}
                      <button
                        type="button"
                        onClick={() =>
                          setInternships((prev) => [
                            ...prev,
                            {
                              has_experience: true,
                              company_name: "",
                              duration_months: 2,
                              domain: "",
                              role_title: "",
                            },
                          ])
                        }
                        className="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-600 hover:text-blue-700"
                      >
                        <Plus className="w-3.5 h-3.5" /> Add another internship
                      </button>
                    </div>
                  )}
                </div>

                {/* Certifications */}
                <div className="pt-4 border-t border-slate-100 space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Award className="w-4 h-4 text-violet-600" />
                      <h4 className="text-sm font-bold text-slate-900">Certifications</h4>
                    </div>
                    <button
                      type="button"
                      onClick={() =>
                        setCertifications((prev) => [
                          ...prev,
                          { title: "", issuing_organisation: "", year_obtained: 2026 },
                        ])
                      }
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-xs font-semibold text-slate-800"
                    >
                      <Plus className="w-3.5 h-3.5" /> Add Certification
                    </button>
                  </div>

                  {certifications.map((cert, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl border border-slate-200 bg-white grid grid-cols-1 sm:grid-cols-3 gap-3 items-center"
                    >
                      <input
                        type="text"
                        placeholder="Certification Name"
                        value={cert.title}
                        onChange={(e) => {
                          const copy = [...certifications];
                          copy[idx] = { ...copy[idx], title: e.target.value };
                          setCertifications(copy);
                        }}
                        className="px-3 py-2 text-sm rounded-xl border border-slate-200"
                      />
                      <input
                        type="text"
                        placeholder="Issuing Organisation (e.g. AWS, Coursera)"
                        value={cert.issuing_organisation}
                        onChange={(e) => {
                          const copy = [...certifications];
                          copy[idx] = { ...copy[idx], issuing_organisation: e.target.value };
                          setCertifications(copy);
                        }}
                        className="px-3 py-2 text-sm rounded-xl border border-slate-200"
                      />
                      <div className="flex items-center gap-2">
                        <input
                          type="number"
                          min={2018}
                          max={2030}
                          placeholder="Year"
                          value={cert.year_obtained || 2026}
                          onChange={(e) => {
                            const copy = [...certifications];
                            copy[idx] = { ...copy[idx], year_obtained: Number(e.target.value) };
                            setCertifications(copy);
                          }}
                          className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 font-mono-num"
                        />
                        <button
                          type="button"
                          onClick={() =>
                            setCertifications((prev) => prev.filter((_, i) => i !== idx))
                          }
                          className="text-rose-600 p-1.5 hover:bg-rose-50 rounded-lg"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {step === 5 && (
              <div className="space-y-5">
                <div>
                  <h3 className="text-base font-bold text-slate-900">
                    Step 5: Soft & Core Professional Skills (1–5)
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Soft skills account for 15% of your Career Readiness Score and guide interview preparation.
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                  {softSkills.map((ss, idx) => (
                    <div
                      key={ss.name}
                      className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 flex items-center justify-between gap-4"
                    >
                      <span className="text-sm font-semibold text-slate-800">{ss.name}</span>
                      <div className="flex items-center gap-1.5">
                        {[1, 2, 3, 4, 5].map((num) => (
                          <button
                            key={num}
                            type="button"
                            onClick={() => {
                              const copy = [...softSkills];
                              copy[idx] = { ...copy[idx], rating: num };
                              setSoftSkills(copy);
                            }}
                            className={`w-8 h-8 rounded-lg text-xs font-bold font-mono-num transition ${
                              ss.rating >= num
                                ? "bg-violet-600 text-white shadow-sm"
                                : "bg-white border border-slate-200 text-slate-500 hover:bg-slate-100"
                            }`}
                          >
                            {num}
                          </button>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {step === 6 && (
              <div className="space-y-5">
                <div>
                  <h3 className="text-base font-bold text-slate-900">
                    Step 6: Target Career Interests
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Select one or more career tracks you are interested in exploring.
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                  {CAREER_INTEREST_OPTIONS.map((role) => {
                    const selected = careerInterests.includes(role);
                    return (
                      <button
                        key={role}
                        type="button"
                        onClick={() =>
                          setCareerInterests((prev) =>
                            prev.includes(role) ? prev.filter((r) => r !== role) : [...prev, role]
                          )
                        }
                        className={`flex items-center justify-between p-3.5 rounded-xl border text-left transition ${
                          selected
                            ? "bg-blue-50 border-blue-500 text-blue-900 shadow-sm"
                            : "bg-white border-slate-200 text-slate-700 hover:border-slate-300"
                        }`}
                      >
                        <span className="text-sm font-semibold">{role}</span>
                        {selected && <CheckCircle2 className="w-4 h-4 text-blue-600 shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}
          </motion.div>
        </AnimatePresence>

        {/* Navigation Footer */}
        <div className="mt-8 pt-5 border-t border-slate-100 flex items-center justify-between gap-3">
          <button
            type="button"
            disabled={step === 1}
            onClick={() => setStep((s) => Math.max(1, s - 1))}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl border border-slate-200 text-xs sm:text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Previous
          </button>

          {step < 6 ? (
            <button
              type="button"
              onClick={() => setStep((s) => Math.min(6, s + 1))}
              className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-[#0A132C] text-white text-xs sm:text-sm font-semibold hover:bg-blue-700 transition"
            >
              Next Step
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              type="button"
              disabled={submitting}
              onClick={handleSubmitFinal}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 text-white text-xs sm:text-sm font-semibold hover:opacity-95 transition shadow-lg shadow-blue-600/20 disabled:opacity-60"
            >
              <Sparkles className="w-4 h-4" />
              {submitting ? "Analyzing with AI..." : "Analyze & Predict Careers"}
            </button>
          )}
        </div>
      </Card>
    </div>
  );
}
