import type {
  AdminAnalyticsResponse,
  AssessmentHistoryItem,
  AssessmentRecord,
  CareerPredictionItem,
  CareerRoleDetail,
  DashboardOverview,
  LearningRoadmap,
  SkillGapResponse,
  StudentProfile,
  User,
} from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const TOKEN_KEY = "career_analyser_token";

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && path !== "/auth/login" && path !== "/auth/register") {
      setStoredToken(null);
    }
    throw new Error(data.error || `Request failed with status ${res.status}`);
  }
  return data as T;
}

export const api = {
  // Authentication
  register: (payload: {
    full_name: string;
    email: string;
    password: string;
    college_name: string;
    degree: string;
    department: string;
    current_year: number;
    graduation_year: number;
  }) =>
    request<{ token: string; user: User; profile: StudentProfile; message: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: { email: string; password: string }) =>
    request<{ token: string; user: User; profile: StudentProfile | null; message: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  logout: () => request<{ message: string }>("/auth/logout", { method: "POST" }),

  forgotPassword: (email: string) =>
    request<{ message: string; email: string }>("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),

  me: () => request<{ user: User; profile: StudentProfile | null }>("/auth/me"),

  // Student Profile
  getProfile: () => request<{ user: User; profile: StudentProfile }>("/student/profile"),
  updateProfile: (payload: Partial<StudentProfile> & { full_name?: string }) =>
    request<{ user: User; profile: StudentProfile; message: string }>("/student/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  // Assessment
  getAssessment: () =>
    request<{
      latest_assessment: AssessmentRecord | null;
      draft_assessment: AssessmentRecord | null;
      catalog: {
        skills: { id?: number; name: string; category: string; is_custom: boolean }[];
        soft_skills: string[];
        career_roles: string[];
      };
    }>("/assessment"),

  submitAssessment: (payload: Record<string, unknown>) =>
    request<{
      message: string;
      assessment: AssessmentRecord;
      readiness?: Record<string, unknown>;
      predictions?: CareerPredictionItem[];
      roadmap_id?: number;
    }>("/assessment", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getHistory: () =>
    request<{ history: AssessmentHistoryItem[]; roadmaps: LearningRoadmap[] }>("/assessment/history"),

  // Careers & Predictions
  predict: (payload: Record<string, unknown> = {}) =>
    request<{ predictions: CareerPredictionItem[]; model_info: Record<string, unknown> }>("/predict", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getCareers: (params?: { search?: string; demand?: string }) => {
    const qs = new URLSearchParams();
    if (params?.search) qs.set("search", params.search);
    if (params?.demand) qs.set("demand", params.demand);
    const query = qs.toString();
    return request<{
      careers: CareerRoleDetail[];
      model_metadata: Record<string, unknown>;
      has_assessment: boolean;
    }>(`/careers${query ? `?${query}` : ""}`);
  },

  // Skill Gap
  getSkillGap: (role?: string) =>
    request<SkillGapResponse>(`/skill-gap${role ? `?role=${encodeURIComponent(role)}` : ""}`),

  analyzeSkillGap: (payload: { role_title: string; assessment_id?: number }) =>
    request<SkillGapResponse>("/skill-gap", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Roadmap
  getRoadmaps: (role?: string) =>
    request<{ roadmaps: LearningRoadmap[]; predicted_roles: string[] }>(
      `/roadmap${role ? `?role=${encodeURIComponent(role)}` : ""}`
    ),

  generateRoadmap: (payload: {
    role_title: string;
    learning_goal?: string;
    weekly_hours_target?: number;
    regenerate?: boolean;
  }) =>
    request<{ roadmap: LearningRoadmap; message: string }>("/roadmap/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateRoadmapProgress: (payload: {
    task_id?: number;
    is_completed?: boolean;
    roadmap_id?: number;
    learning_goal?: string;
    weekly_hours_target?: number;
  }) =>
    request<{ roadmap: LearningRoadmap; message: string }>("/roadmap/progress", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  // Dashboard
  getDashboardOverview: () => request<DashboardOverview>("/dashboard/overview"),

  // Admin
  getAdminAnalytics: () => request<AdminAnalyticsResponse>("/admin/analytics"),
};
