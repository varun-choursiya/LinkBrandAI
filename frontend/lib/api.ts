import { getToken } from "@/lib/storage";
import type { AuthResponse, GeneratedPost, Job, JobsRequestPayload, LinkedInConnectResponse, LinkedInProfileDraft, LinkedInProfileImportResponse, LinkedInPublishResponse, ProfileAnalysis, ResumeAnalysis, UserProfile } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

async function getErrorMessage(response: Response): Promise<string> {
  const fallback = response.status === 401 ? "Please sign in again to continue." : "Request failed";

  try {
    const payload = await response.clone().json();
    if (typeof payload?.detail === "string") {
      return payload.detail;
    }
    if (Array.isArray(payload?.detail)) {
      return payload.detail.map((item: { msg?: string }) => item?.msg).filter(Boolean).join(", ") || fallback;
    }
    if (typeof payload?.message === "string") {
      return payload.message;
    }
  } catch {
    const message = await response.text();
    return message || fallback;
  }

  return fallback;
}

async function request<T>(path: string, options: RequestInit = {}, auth = true): Promise<T> {
  const headers = new Headers(options.headers || {});
  headers.set("Accept", "application/json");

  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  if (auth) {
    const token = getToken();
    if (token) headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(await getErrorMessage(response));
  }

  return response.json() as Promise<T>;
}

export const api = {
  signup: (payload: { full_name: string; email: string; password: string; headline?: string }) =>
    request<AuthResponse>("/auth/signup", { method: "POST", body: JSON.stringify(payload) }, false),
  login: (payload: { email: string; password: string }) =>
    request<AuthResponse>("/auth/login", { method: "POST", body: JSON.stringify(payload) }, false),
  profile: () => request<UserProfile>("/user/profile"),
  linkedinConnectUrl: () => request<LinkedInConnectResponse>("/auth/linkedin/connect-url"),
  importLinkedinProfileDocument: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<LinkedInProfileDraft>("/user/linkedin/import-profile-document", { method: "POST", body: formData });
  },
  saveLinkedinProfileImport: (payload: { draft_id: string; primary_role: string; current_education: string; about: string; skills: string[] }) =>
    request<LinkedInProfileImportResponse>("/user/linkedin/save-profile-import", { method: "POST", body: JSON.stringify(payload) }),
  generatePost: (payload: { topic: string; tone: string }) =>
    request<GeneratedPost>("/generate-post", { method: "POST", body: JSON.stringify(payload) }),
  publishPostToLinkedin: (payload: { content: string }) =>
    request<LinkedInPublishResponse>("/post-to-linkedin", { method: "POST", body: JSON.stringify(payload) }),
  jobs: (payload: JobsRequestPayload) =>
    request<Job[]>("/jobs", { method: "POST", body: JSON.stringify(payload) }),
  analyzeProfile: (payload: { target_role: string }) =>
    request<ProfileAnalysis>("/analyze-profile", { method: "POST", body: JSON.stringify(payload) }),
  analyzeResume: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<ResumeAnalysis>("/resume/analyze", { method: "POST", body: formData });
  }
};
