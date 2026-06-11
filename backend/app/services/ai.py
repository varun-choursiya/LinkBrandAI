import json
import re
from textwrap import dedent
from urllib.parse import quote_plus

import httpx
from openai import OpenAI
from openai import OpenAIError

from app.core.config import settings
from app.models.user import User
from app.schemas.analyze import AnalyzeProfileResponse
from app.schemas.post import GeneratedPost
from app.schemas.resume import ResumeAnalysisResponse

ROLE_KEYWORDS = {
    "data analyst": {"sql", "analytics", "data visualization", "power bi", "tableau", "excel", "python", "dashboard", "statistics"},
    "machine learning engineer": {"machine learning", "tensorflow", "pytorch", "python", "ai", "ml", "deployment", "model training", "deep learning"},
    "data scientist": {"machine learning", "statistics", "python", "sql", "analytics", "ai", "data visualization", "experimentation", "data cleaning"},
    "frontend developer": {"html", "css", "javascript", "react", "frontend", "ui", "responsive design", "typescript"},
    "business analyst": {"sql", "analytics", "stakeholders", "dashboard", "excel", "requirements", "reporting", "business intelligence"},
    "software developer": {"python", "c++", "javascript", "algorithms", "backend", "api", "git", "problem solving"},
}
MAX_JOB_RESULTS = 10
POSTED_DATE_MAP = {
    "all": "all",
    "today": "today",
    "3days": "3days",
    "week": "week",
    "month": "month",
}


def _get_client() -> OpenAI | None:
    if not settings.openai_api_key:
        return None
    return OpenAI(api_key=settings.openai_api_key)


def _fallback_post(topic: str, tone: str) -> dict:
    tone_openers = {
        "professional": "One strategic shift professionals keep underestimating:",
        "storytelling": "Three years ago, I would have ignored this lesson completely.",
        "viral": "Most people are posting on LinkedIn the hard way.",
    }
    return {
        "hook": tone_openers[tone],
        "body": f"{topic} is not just another trend. It is a durable lever for credibility, pipeline, and career momentum. The strongest operators turn their daily execution into clear stories that teach, build trust, and invite conversation.",
        "cta": "What is one insight from your own work that deserves to be shared this week?",
        "hashtags": ["#LinkedInGrowth", "#PersonalBranding", "#CareerStrategy", "#ThoughtLeadership"],
    }


def generate_post(topic: str, tone: str, user: User) -> GeneratedPost:
    client = _get_client()
    data: dict

    if client:
        prompt = dedent(
            f'''
            You are writing a polished LinkedIn post for {user.full_name}, a professional whose headline is:
            "{user.headline}".

            Topic: {topic}
            Tone: {tone}

            Return strict JSON with keys: hook, body, cta, hashtags.
            hashtags must be an array of short hashtags with a leading #.
            '''
        ).strip()
        try:
            completion = client.responses.create(model=settings.openai_model, input=prompt)
            data = json.loads(completion.output_text.strip())
        except (OpenAIError, json.JSONDecodeError, ValueError, KeyError, TypeError):
            data = _fallback_post(topic, tone)
    else:
        data = _fallback_post(topic, tone)

    full_post = "\n\n".join([data["hook"], data["body"], data["cta"], " ".join(data["hashtags"])])
    return GeneratedPost(
        hook=data["hook"],
        body=data["body"],
        cta=data["cta"],
        hashtags=data["hashtags"],
        full_post=full_post,
    )


def analyze_resume_text(text: str) -> ResumeAnalysisResponse:
    normalized = text.lower()
    keyword_bank = ["leadership", "strategy", "stakeholders", "growth", "analytics", "ai", "product", "content"]
    keyword_gaps = [word for word in keyword_bank if word not in normalized][:5]
    ats_score = max(42, min(96, 88 - len(keyword_gaps) * 7 + min(len(text) // 400, 8)))
    rewritten_bullets = [
        "Led cross-functional initiatives that improved campaign performance and increased qualified pipeline.",
        "Built data-informed content systems that strengthened brand consistency and audience engagement.",
        "Partnered with stakeholders to translate business goals into measurable GTM execution.",
    ]
    suggestions = [
        "Quantify outcomes with percentages, revenue impact, or time saved.",
        "Mirror target role keywords more directly in the summary and experience bullets.",
        "Start bullets with stronger action verbs and reduce generic responsibilities.",
    ]
    return ResumeAnalysisResponse(
        ats_score=ats_score,
        keyword_gaps=keyword_gaps,
        rewritten_bullets=rewritten_bullets,
        suggestions=suggestions,
    )


def _user_skill_tokens(user: User) -> set[str]:
    imported = [item.strip().lower() for item in (user.linkedin_skills or "").split("|") if item.strip()]
    starter = [skill.name.lower() for skill in user.skills]
    about_tokens = [token.strip().lower() for token in re.split(r"[^a-zA-Z+#]+", user.linkedin_about or "") if len(token.strip()) > 2]
    headline_tokens = [token.strip().lower() for token in re.split(r"[^a-zA-Z+#]+", user.headline or "") if len(token.strip()) > 2]
    primary_role_tokens = [token.strip().lower() for token in re.split(r"[^a-zA-Z+#]+", user.primary_role or "") if len(token.strip()) > 2]
    return set(imported + starter + about_tokens + headline_tokens + primary_role_tokens)


def _infer_target_roles(user_skills: set[str], primary_role: str | None = None) -> list[str]:
    scored_roles = []
    normalized_role = (primary_role or "").lower()
    for role, signals in ROLE_KEYWORDS.items():
        score = len(user_skills.intersection(signals))
        if normalized_role and role in normalized_role:
            score += 3
        if score > 0:
            scored_roles.append((role, score))
    scored_roles.sort(key=lambda item: item[1], reverse=True)
    roles = [role for role, _ in scored_roles[:2]]
    if roles:
        return roles
    if normalized_role:
        return [normalized_role]
    return ["data analyst", "machine learning engineer"]


def analyze_profile(user: User, target_role: str) -> AnalyzeProfileResponse:
    user_skills = _user_skill_tokens(user)
    normalized_target = target_role.lower().strip()

    desired_skills = ROLE_KEYWORDS.get(normalized_target)
    if desired_skills is None:
        desired_skills = set()
        for role, skills in ROLE_KEYWORDS.items():
            if normalized_target in role or role in normalized_target:
                desired_skills.update(skills)
        if not desired_skills:
            desired_skills = {"communication", "analytics", "problem solving", "collaboration", "project execution"}

    matched_skills = sorted(skill for skill in desired_skills if skill in user_skills)
    missing_skills = sorted(skill for skill in desired_skills if skill not in user_skills)

    profile_role = (user.primary_role or user.headline or "").lower()
    about_present = bool((user.linkedin_about or "").strip())

    improvement_tips = []
    if normalized_target not in profile_role and all(part not in profile_role for part in normalized_target.split()[:2]):
        improvement_tips.append(f"Update your primary role and headline to explicitly position yourself for {target_role} roles.")
    if not about_present:
        improvement_tips.append("Add a stronger About section with your technical strengths, projects, and the business impact of your work.")
    if len(matched_skills) < 4:
        improvement_tips.append("Add more proof-backed skills and project bullets that align with the target role requirements.")
    improvement_tips.append("Feature 2-3 portfolio or project links that directly support this role direction.")
    improvement_tips.append("Use role-specific keywords consistently across primary role, About, projects, and experience sections.")

    content_strategy = [
        f"Post weekly breakdowns of projects or experiments that show your readiness for {target_role} work.",
        "Share one data-backed learning each week from your coursework, projects, or internships.",
        "Turn one portfolio project into a story post: problem, approach, tools used, and outcome.",
    ]
    if "machine learning" in desired_skills:
        content_strategy.append("Publish simple explainers on ML concepts, model results, or deployment lessons from your projects.")
    if "sql" in desired_skills or "analytics" in desired_skills:
        content_strategy.append("Share dashboard, SQL, or analytics case studies that show how you turn raw data into decisions.")

    return AnalyzeProfileResponse(
        missing_skills=missing_skills[:8],
        improvement_tips=improvement_tips[:5],
        content_strategy=content_strategy[:5],
    )


def _build_job_search_url(title: str, company: str, location: str) -> str:
    keywords = quote_plus(f"{title} {company}".strip())
    job_location = quote_plus((location or "Remote").strip())
    return f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={job_location}"


def _score_job(job: dict, user_skills: set[str]) -> dict:
    text = " ".join(
        [
            str(job.get("title", "")),
            str(job.get("description", "")),
            str(job.get("company", "")),
        ]
    ).lower()
    matched = sorted({skill for skill in user_skills if skill and skill in text})

    relevant_skills = [skill for skill in user_skills if len(skill) > 2][:12]
    missing = [skill for skill in relevant_skills if skill not in matched][:3]
    match_percent = min(97, max(55, 58 + len(matched) * 10 - len(missing) * 2))

    if not job.get("apply_url"):
        job["apply_url"] = _build_job_search_url(job.get("title", "Job"), job.get("company", ""), job.get("location", "Remote"))

    job["match_percent"] = match_percent
    job["missing_skills"] = missing
    job["_match_hits"] = len(matched)
    job["_text_blob"] = text
    return job


def _job_is_relevant(job: dict, preferred_roles: list[str], user_skills: set[str]) -> bool:
    text = job.get("_text_blob") or " ".join(
        [str(job.get("title", "")), str(job.get("description", "")), str(job.get("company", ""))]
    ).lower()
    if any(role in text for role in preferred_roles):
        return True
    return len({skill for skill in user_skills if skill in text}) >= 2


def _work_mode_matches(job: dict, work_mode: str) -> bool:
    if work_mode == "all":
        return True
    location_text = str(job.get("location", "")).lower()
    description_text = str(job.get("description", "")).lower()
    combined = f"{location_text} {description_text}"
    if work_mode == "remote":
        return "remote" in combined
    if work_mode == "hybrid":
        return "hybrid" in combined
    if work_mode == "onsite":
        return all(keyword not in combined for keyword in ["remote", "hybrid"])
    return True


def _apply_filters(jobs: list[dict], relevance: str, work_mode: str) -> list[dict]:
    filtered = [job for job in jobs if _work_mode_matches(job, work_mode)]
    if relevance == "high":
        filtered = [job for job in filtered if job["match_percent"] >= 70]
    elif relevance == "medium":
        filtered = [job for job in filtered if job["match_percent"] >= 60]
    return filtered[:MAX_JOB_RESULTS]


def _job_identity(job: dict) -> tuple[str, str, str, str]:
    apply_url = str(job.get("apply_url") or "").strip().lower()
    title = re.sub(r"\s+", " ", str(job.get("title") or "").strip().lower())
    company = re.sub(r"\s+", " ", str(job.get("company") or "").strip().lower())
    location = re.sub(r"\s+", " ", str(job.get("location") or "").strip().lower())
    return (apply_url, title, company, location)


def _dedupe_jobs(jobs: list[dict]) -> list[dict]:
    unique: dict[tuple[str, str, str, str], dict] = {}
    for job in jobs:
        key = _job_identity(job)
        existing = unique.get(key)
        if not existing or (
            job.get("match_percent", 0),
            job.get("_match_hits", 0),
            len(str(job.get("description") or "")),
        ) > (
            existing.get("match_percent", 0),
            existing.get("_match_hits", 0),
            len(str(existing.get("description") or "")),
        ):
            unique[key] = job
    return list(unique.values())


def _fallback_jobs(user: User, location: str, relevance: str, work_mode: str) -> list[dict]:
    jobs = [
        {
            "title": "Data Analyst Intern",
            "company": "InsightGrid",
            "location": location,
            "description": "Work with SQL, dashboards, stakeholder reporting, and business intelligence workflows.",
        },
        {
            "title": "Machine Learning Intern",
            "company": "ModelNest",
            "location": "Remote",
            "description": "Support model experimentation, Python pipelines, TensorFlow workflows, and applied ML use cases.",
        },
        {
            "title": "Frontend Developer Intern",
            "company": "PixelSprint",
            "location": "Hybrid",
            "description": "Build responsive UI with HTML, CSS, and frontend product collaboration.",
        },
        {
            "title": "Business Intelligence Analyst",
            "company": "DashFlow",
            "location": location,
            "description": "Create reporting layers, visualize performance data, and turn complex datasets into decisions.",
        },
        {
            "title": "Junior Data Scientist",
            "company": "SignalMind",
            "location": location,
            "description": "Build predictive models, analyze datasets, and support AI experimentation with Python and SQL.",
        },
        {
            "title": "Python Developer Intern",
            "company": "CodeRiver",
            "location": "Remote",
            "description": "Develop backend scripts, data workflows, and automation features using Python.",
        },
        {
            "title": "Analytics Intern",
            "company": "MetricLoop",
            "location": location,
            "description": "Work on reporting, dashboards, trend analysis, and decision-support systems.",
        },
        {
            "title": "SQL Developer",
            "company": "DataDock",
            "location": location,
            "description": "Write queries, manage relational datasets, and support business reporting pipelines.",
        },
        {
            "title": "Computer Vision Intern",
            "company": "VisionArc",
            "location": "Remote",
            "description": "Experiment with machine learning pipelines and visual AI prototypes.",
        },
        {
            "title": "BI Analyst Intern",
            "company": "ChartWorks",
            "location": location,
            "description": "Transform data into business insights using dashboards, KPIs, and stakeholder reports.",
        },
    ]

    user_skills = _user_skill_tokens(user)
    preferred_roles = _infer_target_roles(user_skills, user.primary_role)
    scored = [_score_job(job, user_skills) for job in jobs]
    scored = [job for job in scored if _job_is_relevant(job, preferred_roles, user_skills)]
    scored = _dedupe_jobs(scored)
    scored.sort(key=lambda item: (item.get("match_percent", 0), item.get("_match_hits", 0)), reverse=True)
    return _apply_filters(scored, relevance, work_mode)


def _parse_rapidapi_jobs(payload: object) -> list[dict]:
    if isinstance(payload, dict):
        for key in ["data", "jobs", "results"]:
            if isinstance(payload.get(key), list):
                return payload[key]
    if isinstance(payload, list):
        return payload
    return []


def recommend_jobs(user: User, location: str, relevance: str, work_mode: str = "all", posted_date: str = "all") -> list[dict]:
    user_skills = _user_skill_tokens(user)
    preferred_roles = _infer_target_roles(user_skills, user.primary_role)

    if settings.rapidapi_key and settings.rapidapi_host and settings.rapidapi_jobs_url:
        try:
            primary_role = user.primary_role or preferred_roles[0]
            query = quote_plus(f"{primary_role} jobs in {location}".strip())
            url = settings.rapidapi_jobs_url.format(
                query=query,
                location=quote_plus(location),
                date_posted=POSTED_DATE_MAP.get(posted_date, "all"),
            )
            response = httpx.get(
                url,
                headers={
                    "X-RapidAPI-Key": settings.rapidapi_key,
                    "X-RapidAPI-Host": settings.rapidapi_host,
                },
                timeout=20.0,
            )
            response.raise_for_status()
            raw_jobs = _parse_rapidapi_jobs(response.json())
            jobs = []
            for item in raw_jobs[:30]:
                title = item.get("job_title") or item.get("title") or item.get("name") or "Untitled role"
                company = item.get("employer_name") or item.get("company") or item.get("organization") or "Unknown company"
                job_location = item.get("job_city") or item.get("location") or item.get("job_country") or location
                description = item.get("job_description") or item.get("description") or "Job description unavailable."
                apply_url = item.get("job_apply_link") or item.get("apply_link") or item.get("url") or item.get("job_url")
                jobs.append(
                    _score_job(
                        {
                            "title": title,
                            "company": company,
                            "location": job_location,
                            "description": str(description)[:320],
                            "apply_url": apply_url,
                        },
                        user_skills,
                    )
                )
            jobs = [job for job in jobs if _job_is_relevant(job, preferred_roles, user_skills)]
            if jobs:
                jobs = _dedupe_jobs(jobs)
                jobs.sort(key=lambda item: (item.get("match_percent", 0), item.get("_match_hits", 0)), reverse=True)
                return _apply_filters(jobs, relevance, work_mode)
        except Exception:
            pass

    return _fallback_jobs(user, location, relevance, work_mode)
