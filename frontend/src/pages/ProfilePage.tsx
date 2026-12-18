import React, { useEffect, useState } from "react";
import { CheckCircle2, Save } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { Card, SectionHeader } from "../components/ui/Card";

export function ProfilePage() {
  const { user, profile, refreshUser } = useAuth();
  const [form, setForm] = useState({
    full_name: "",
    college_name: "",
    degree: "B.Tech",
    department: "",
    current_year: 3,
    graduation_year: 2027,
    cgpa: "",
    academic_performance: "First Class",
    bio: "",
    github_url: "",
    linkedin_url: "",
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api.getProfile().then((res) => {
      setForm({
        full_name: res.user.full_name || "",
        college_name: res.profile.college_name || "",
        degree: res.profile.degree || "B.Tech",
        department: res.profile.department || "",
        current_year: res.profile.current_year || 3,
        graduation_year: res.profile.graduation_year || 2027,
        cgpa: res.profile.cgpa !== null && res.profile.cgpa !== undefined ? String(res.profile.cgpa) : "",
        academic_performance: res.profile.academic_performance || "First Class",
        bio: res.profile.bio || "",
        github_url: res.profile.github_url || "",
        linkedin_url: res.profile.linkedin_url || "",
      });
    });
  }, [user, profile]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    setError("");
    try {
      await api.updateProfile({
        ...form,
        current_year: Number(form.current_year),
        graduation_year: Number(form.graduation_year),
        cgpa: form.cgpa ? Number(form.cgpa) : null,
      });
      await refreshUser();
      setMessage("Student profile updated successfully.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update profile");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <Card>
        <SectionHeader
          title="Student Profile & Academic Details"
          subtitle={`Signed in as ${user?.email} (${user?.role})`}
        />

        {message && (
          <div className="mb-4 p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-medium text-emerald-800 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            {message}
          </div>
        )}
        {error && (
          <div className="mb-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs font-medium text-rose-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
              <input
                type="text"
                required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">College Name</label>
              <input
                type="text"
                value={form.college_name}
                onChange={(e) => setForm({ ...form, college_name: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Degree</label>
              <input
                type="text"
                value={form.degree}
                onChange={(e) => setForm({ ...form, degree: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Department</label>
              <input
                type="text"
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Current Year</label>
              <select
                value={form.current_year}
                onChange={(e) => setForm({ ...form, current_year: Number(e.target.value) })}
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
                value={form.graduation_year}
                onChange={(e) => setForm({ ...form, graduation_year: Number(e.target.value) })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">CGPA</label>
              <input
                type="number"
                step="0.05"
                min={0}
                max={10}
                value={form.cgpa}
                onChange={(e) => setForm({ ...form, cgpa: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 font-mono-num"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">GitHub URL</label>
              <input
                type="url"
                value={form.github_url}
                onChange={(e) => setForm({ ...form, github_url: e.target.value })}
                placeholder="https://github.com/username"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">LinkedIn URL</label>
              <input
                type="url"
                value={form.linkedin_url}
                onChange={(e) => setForm({ ...form, linkedin_url: e.target.value })}
                placeholder="https://linkedin.com/in/username"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Short Bio</label>
              <textarea
                rows={3}
                value={form.bio}
                onChange={(e) => setForm({ ...form, bio: e.target.value })}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200"
              />
            </div>
          </div>

          <div className="pt-2 flex justify-end">
            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[#0A132C] text-white text-sm font-semibold hover:bg-blue-700 transition disabled:opacity-60"
            >
              <Save className="w-4 h-4" />
              {saving ? "Saving..." : "Save Profile"}
            </button>
          </div>
        </form>
      </Card>
    </div>
  );
}
