export interface User {
  id: number;
  full_name: string;
  email: string;
  role: "student" | "admin";
  is_active: boolean;
  last_login_at: string | null;
  created_at: string | null;
}

export interface StudentProfile {
  id: number;
  user_id: number;
  full_name?: string;
  email?: string;
  college_name: string;
  degree: string;
  department: string;
  current_year: number;
  graduation_year: number;
  cgpa: number | null;
  academic_performance: string | null;
  bio: string | null;
  linkedin_url: string | null;
  github_url: string | null;
  career_interests: string[];
  updated_at: string | null;
}

export interface SkillItem {
  id?: number;
  skill_id?: number;
  name: string;
  category: string;
  is_custom?: boolean;
  proficiency: number; // 1-5
}

export interface ProjectItem {
  id?: number;
  title: string;
  description: string;
  technologies: string[];
  complexity: "Beginner" | "Intermediate" | "Advanced";
  completion_status: "Completed" | "In Progress" | "Planned";
  github_url?: string | null;
  live_demo_url?: string | null;
}

export interface InternshipItem {
  id?: number;
  has_experience: boolean;
  company_name: string;
  duration_months: number;
  domain: string;
  role_title?: string | null;
}

export interface CertificationItem {
  id?: number;
  title: string;
  issuing_organisation: string;
  year_obtained?: number | null;
  credential_url?: string | null;
}

export interface SoftSkillItem {
  id?: number;
  name: string;
  rating: number; // 1-5
}

export interface CareerPredictionItem {
  id?: number;
  assessment_id?: number;
  role_title: string;
  slug?: string;
  rank: number;
  match_percentage: number;
  prediction_confidence: number;
  required_skills: string[];
  existing_skills: string[];
  missing_skills: string[];
  explanation: string;
}

export interface CategoryScores {
  technical_skills: number;
  academic_performance: number;
  projects: number;
  internships: number;
  certifications: number;
  soft_skills: number;
}

export interface AssessmentRecord {
  id: number;
  user_id: number;
  status: "draft" | "completed";
  current_step: number;
  degree: string;
  department: string;
  current_year: number;
  graduation_year: number;
  cgpa: number;
  academic_performance: string;
  career_interests: string[];
  overall_readiness_score: number;
  readiness_level: string;
  category_scores: CategoryScores;
  strengths: string[];
  areas_for_improvement: string[];
  skills: SkillItem[];
  projects: ProjectItem[];
  internships: InternshipItem[];
  certifications: CertificationItem[];
  soft_skills: SoftSkillItem[];
  predictions: CareerPredictionItem[];
  created_at: string;
  updated_at: string;
}

export interface LearningResource {
  title: string;
  url: string;
  provider: string;
}

export interface SkillGapItem {
  id?: number;
  role_title: string;
  skill_name: string;
  status: "existing" | "needs_improvement" | "missing";
  current_proficiency: number;
  target_proficiency: number;
  priority: "High Priority" | "Medium Priority" | "Low Priority";
  estimated_duration: string;
  recommended_resources: LearningResource[];
}

export interface SkillGapResponse {
  assessment_id?: number | null;
  predicted_roles?: string[];
  selected_role?: string;
  role_title: string;
  existing_skills: string[];
  needs_improvement_skills: string[];
  missing_skills: string[];
  gaps: SkillGapItem[];
}

export interface RoadmapTaskItem {
  id: number;
  roadmap_id: number;
  phase: string;
  phase_number: number;
  order_index: number;
  topic: string;
  description: string;
  priority: string;
  estimated_duration: string;
  week_number: number;
  resources: LearningResource[];
  is_completed: boolean;
  completed_at: string | null;
}

export interface LearningRoadmap {
  id: number;
  user_id: number;
  assessment_id: number;
  role_title: string;
  learning_goal: string;
  weekly_hours_target: number;
  completion_percentage: number;
  completed_tasks: number;
  total_tasks: number;
  tasks: RoadmapTaskItem[];
  created_at: string;
  updated_at: string;
}

export interface CareerRoleDetail {
  id: number;
  slug: string;
  title: string;
  overview: string;
  required_technical_skills: {
    name: string;
    weight: number;
    target_proficiency: number;
    priority: string;
  }[];
  required_soft_skills: string[];
  common_tools: string[];
  responsibilities: string[];
  suggested_projects: string[];
  interview_topics: string[];
  avg_entry_salary_range: string;
  demand_level: string;
  compatibility_score: number | null;
  prediction_confidence: number | null;
  existing_skills: string[];
  missing_skills: string[];
  explanation: string | null;
}

export interface AssessmentHistoryItem {
  id: number;
  user_id: number;
  assessment_id: number;
  readiness_score: number;
  readiness_level: string;
  top_predicted_role: string;
  top_match_percentage: number;
  score_delta?: number;
  category_scores: CategoryScores;
  top_predictions_snapshot: {
    role_title: string;
    match_percentage: number;
    prediction_confidence: number;
  }[];
  missing_skills_count: number;
  created_at: string;
}

export interface DashboardOverview {
  has_assessment: boolean;
  has_draft: boolean;
  student: {
    full_name: string;
    email: string;
    college_name: string;
    degree: string;
    department: string;
    current_year: number;
  };
  overview: {
    readiness_score: number;
    readiness_level: string;
    top_recommended_career: CareerPredictionItem | null;
    overall_skill_completion: number;
    roadmap_progress: number;
    latest_analysis_date: string | null;
  };
  category_scores?: CategoryScores;
  strengths?: string[];
  areas_for_improvement?: string[];
  radar_data?: { category: string; score: number; skill_count: number }[];
  top_predictions?: CareerPredictionItem[];
  strongest_skills?: SkillItem[];
  skill_gap_breakdown?: SkillGapItem[];
  critical_missing_skills?: SkillGapItem[];
  learning_phase_progress?: {
    phase: string;
    full_phase: string;
    completed: number;
    total: number;
    percentage: number;
  }[];
  active_roadmap?: LearningRoadmap | null;
  recommended_next_actions?: { title: string; detail: string; type: string }[];
  recent_history?: AssessmentHistoryItem[];
}

export interface AdminAnalyticsResponse {
  summary: {
    total_students: number;
    total_assessments_completed: number;
    average_readiness_score: number;
    active_roadmaps: number;
  };
  most_recommended_roles: {
    role_title: string;
    count: number;
    avg_match_percentage: number;
  }[];
  most_common_skill_gaps: {
    skill_name: string;
    occurrences: number;
    priority: string;
  }[];
  readiness_distribution: {
    level: string;
    count: number;
  }[];
  student_activity: {
    id: number;
    full_name: string;
    email: string;
    college_name: string;
    department: string;
    current_year: number | null;
    assessments_count: number;
    latest_readiness_score: number | null;
    readiness_level: string;
    top_recommended_role: string;
    roadmap_progress: number;
    last_active: string | null;
  }[];
}
