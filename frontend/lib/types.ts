export type UserProfile = {
  id: number;
  full_name: string;
  email: string;
  headline: string;
  primary_role?: string | null;
  current_company?: string | null;
  current_education?: string | null;
  avatar_url: string;
  linkedin_url?: string | null;
  location: string;
  connections: number;
  posts: number;
  activity_score: number;
  top_skills: string[];
  linkedin_connected: boolean;
  linkedin_member_id?: string | null;
  linkedin_profile_document_uploaded: boolean;
  linkedin_about?: string | null;
  linkedin_skills: string[];
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
  user: UserProfile;
};

export type LinkedInConnectResponse = {
  authorization_url: string;
};

export type LinkedInProfileDraft = {
  draft_id: string;
  headline?: string | null;
  primary_role?: string | null;
  current_education?: string | null;
  about?: string | null;
  skills: string[];
};

export type LinkedInProfileImportResponse = {
  message: string;
  headline?: string | null;
  primary_role?: string | null;
  current_company?: string | null;
  current_education?: string | null;
  about?: string | null;
  skills: string[];
};

export type LinkedInPublishResponse = {
  message: string;
  post_id: string;
};

export type GeneratedPost = {
  hook: string;
  body: string;
  cta: string;
  hashtags: string[];
  full_post: string;
};

export type Job = {
  id: number;
  title: string;
  company: string;
  location: string;
  match_percent: number;
  missing_skills: string[];
  description: string;
  apply_url?: string | null;
};

export type ResumeAnalysis = {
  ats_score: number;
  keyword_gaps: string[];
  rewritten_bullets: string[];
  suggestions: string[];
};

export type ProfileAnalysis = {
  missing_skills: string[];
  improvement_tips: string[];
  content_strategy: string[];
};

export type JobsRequestPayload = {
  location: string;
  relevance: string;
  work_mode: string;
  posted_date: string;
};
