import re
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User
from app.schemas.user import LinkedInProfileDraftResponse, LinkedInProfileImportResponse, LinkedInProfileSaveRequest

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None

ALLOWED_EXTENSIONS = {".pdf"}
SKILL_SPLIT = re.compile(r"[,|/\n\u2022]+")
YEAR_RANGE_RE = re.compile(r"\b20\d{2}\s*[-–]\s*20\d{2}\b")
PDF_NOISE_PATTERNS = [
    re.compile(r"%PDF-\d\.\d", re.IGNORECASE),
    re.compile(r"<[^>]+>"),
    re.compile(r"/Author\s*\([^)]*\)", re.IGNORECASE),
    re.compile(r"/Producer\s*\([^)]*\)", re.IGNORECASE),
    re.compile(r"/CreationDate\s*\([^)]*\)", re.IGNORECASE),
    re.compile(r"/Subject\s*\([^)]*\)", re.IGNORECASE),
    re.compile(r"/Title\s*\([^)]*\)", re.IGNORECASE),
    re.compile(r"\b(?:obj|endobj|stream|endstream|xref|trailer|catalog|pages|font|length|filter|type)\b", re.IGNORECASE),
]
BAD_PHRASES = [
    "resume generated from profile", "apache fop version", "application/pdf", "rdf:description", "metadatadate",
    "pdfversion", "dc:description", "dc:creator", "dc:format", "dc:title", "dc:language", "creationdate",
    "producer", "author (linkedin)",
]
BAD_SKILL_TOKENS = {
    "resume", "linkedin", "author", "subject", "producer", "creationdate", "apache fop version 2.3",
    "application/pdf", "pdfversion", "metadata", "type", "length", "filter", "technologies",
    "technical skills", "additional", "role performed", "technologies used", "description", "intro of tableau",
}
ROLE_HINTS = {
    "data", "science", "analytics", "analyst", "machine learning", "python", "sql",
    "developer", "engineer", "visualization", "ai", "software", "frontend", "cloud", "enthusiast"
}
ROLE_STOPWORDS = {
    "python", "sql", "c", "c++", "java", "javascript", "typescript", "tensorflow", "streamlit",
    "machine learning", "deep learning", "data visualization", "html", "css", "react", "tableau",
    "power bi", "git", "excel"
}
ROLE_SIGNAL_WORDS = {"enthusiast", "analyst", "engineer", "scientist", "developer", "specialist"}
SECTION_BOUNDARIES = [
    "experience", "education", "certifications", "projects", "languages", "about", "summary", "contact",
    "portfolio", "technical skills", "additional", "skills", "top skills", "core skills"
]
MULTI_WORD_SKILLS = [
    "data visualization", "machine learning", "deep learning", "power bi", "computer vision",
    "natural language processing", "database management", "front-end development", "frontend development"
]
HEADLINE_BLOCKLIST = [
    "college", "university", "bachelor", "b.tech", "btech", "gpa", "technologies used", "role performed",
    "description", "certification", "project", "contact", "mobile", "indore", "madhya pradesh"
]
EDUCATION_KEYWORDS = ["college", "university", "institute", "school of engineering", "academy"]


def _sanitize_text(value: str) -> str:
    value = value.replace("\x00", " ").replace("\r", "\n")
    value = re.sub(r"[\t\f\v]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def _is_noise_text(value: str) -> bool:
    lowered = value.lower()
    hits = sum(1 for phrase in BAD_PHRASES if phrase in lowered)
    xml_like = lowered.count("<") + lowered.count(">")
    return hits >= 2 or xml_like > 8


def _clean_pdf_text(value: str) -> str:
    cleaned = value
    for pattern in PDF_NOISE_PATTERNS:
        cleaned = pattern.sub(" ", cleaned)
    cleaned = re.sub(r"\b[0-9]+\s+[0-9]+\s+R\b", " ", cleaned)
    return _sanitize_text(cleaned)


def _extract_pdf_text(content: bytes) -> str:
    if PdfReader is not None:
        try:
            reader = PdfReader(BytesIO(content))
            pages = []
            for page in reader.pages:
                page_text = page.extract_text() or ""
                page_text = _clean_pdf_text(page_text)
                if page_text and not _is_noise_text(page_text):
                    pages.append(page_text)
            text = "\n\n".join(pages)
            if text.strip():
                return text
        except Exception:
            pass

    decoded = content.decode("latin-1", errors="ignore")
    printable_chunks = []
    current = []
    for char in decoded:
        if char == "\x00":
            continue
        if char.isprintable() and char not in "\x0b\x0c":
            current.append(char)
        else:
            if len(current) >= 4:
                printable_chunks.append("".join(current))
            current = []
    if len(current) >= 4:
        printable_chunks.append("".join(current))
    fallback = _clean_pdf_text("\n".join(printable_chunks[:250]))
    return "" if _is_noise_text(fallback) else fallback


def _find_section(text: str, labels: list[str], stop_labels: list[str]) -> str | None:
    lower = text.lower()
    starts = []
    for label in labels:
        idx = lower.find(label)
        if idx != -1:
            starts.append((idx, label))
    if not starts:
        return None
    start_idx, label = min(starts, key=lambda item: item[0])
    content_start = start_idx + len(label)
    end_positions = [lower.find(stop, content_start) for stop in stop_labels if lower.find(stop, content_start) != -1]
    end_idx = min(end_positions) if end_positions else min(len(text), content_start + 900)
    extracted = text[content_start:end_idx]
    extracted = re.sub(r"\s+", " ", extracted).strip(" :-\n\t")
    if not extracted or _is_noise_text(extracted):
        return None
    return extracted[:700]


def _get_lines(text: str) -> list[str]:
    return [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]


def _extract_skill_block(text: str) -> str | None:
    lower = text.lower()
    labels = ["top skills", "core skills", "skills"]
    for label in labels:
        start_idx = lower.find(label)
        if start_idx == -1:
            continue
        start_line = text[:start_idx].count("\n")
        lines = [line.strip() for line in text.splitlines()]
        collected = []
        first_line = lines[start_line] if start_line < len(lines) else ""
        if ":" in first_line and first_line.lower().startswith(label):
            inline = first_line.split(":", 1)[1].strip()
            if inline:
                collected.append(inline)
        for line in lines[start_line + 1:]:
            normalized = line.lower().strip(" :")
            if not normalized:
                if collected:
                    break
                continue
            if normalized in SECTION_BOUNDARIES or normalized.startswith("experience") or normalized.startswith("education") or normalized.startswith("certifications") or normalized.startswith("projects"):
                break
            collected.append(line.strip())
            if len(collected) >= 16:
                break
        block = "\n".join(collected).strip()
        if block:
            return block
    return None


def _split_compound_skill(part: str) -> list[str]:
    item = re.sub(r"\s+", " ", part).strip(" -|,;:")
    if not item:
        return []

    lowered = item.lower()
    for phrase in MULTI_WORD_SKILLS:
        if lowered == phrase:
            return [item.title() if phrase != "power bi" else "Power BI"]

    if len(item.split()) <= 3:
        return [item]

    pieces = re.findall(r"[A-Z][a-zA-Z+#]*?(?=\s+[A-Z]|$)|[A-Z]{2,}(?=\s+[A-Z]|$)", item)
    normalized_pieces = [piece.strip() for piece in pieces if piece.strip()]
    if len(normalized_pieces) >= 2:
        return normalized_pieces
    return [item]


def _extract_skills(text: str) -> list[str]:
    section = _extract_skill_block(text) or _find_section(
        text,
        ["skills", "top skills", "core skills"],
        ["experience", "education", "certifications", "projects", "languages", "about", "summary"],
    )
    if not section:
        return []

    section = section.replace("Data\nVisualization", "Data Visualization")
    section = section.replace("Machine\nLearning", "Machine Learning")
    raw_parts = [part.strip(" -") for part in SKILL_SPLIT.split(section)]
    parts: list[str] = []
    for raw in raw_parts:
        parts.extend(_split_compound_skill(raw))

    cleaned = []
    seen = set()
    for part in parts:
        normalized = part.lower().strip()
        if normalized in BAD_SKILL_TOKENS:
            continue
        if any(block in normalized for block in ["apr ", "august", "2025", "2026", "gpa", "linkbrand ai", "e-commerce recommendation"]):
            continue
        if normalized.startswith("%pdf") or normalized.startswith("author") or normalized.startswith("title"):
            continue
        if any(phrase in normalized for phrase in ["apache fop", "application/pdf", "creationdate", "producer", "rdf:", "dc:"]):
            continue
        if 2 <= len(part) <= 40 and any(ch.isalpha() for ch in part):
            if normalized not in seen:
                seen.add(normalized)
                cleaned.append(part)
        if len(cleaned) >= 16:
            break
    return cleaned


def _looks_like_headline(line: str, user: User) -> bool:
    normalized = line.lower().strip()
    if not normalized or _is_noise_text(line):
        return False
    if user.full_name.lower() in normalized:
        return False
    if YEAR_RANGE_RE.search(normalized):
        return False
    if any(token in normalized for token in HEADLINE_BLOCKLIST):
        return False
    if any(token in normalized for token in ["linkedin.com", "github.com"]):
        return False
    if len(line) < 12 or len(line) > 180:
        return False
    return any(hint in normalized for hint in ROLE_HINTS) or "|" in line or "-" in line


def _extract_headline(text: str, user: User) -> str | None:
    explicit = _find_section(text, ["headline", "title", "professional headline"], ["about", "summary", "experience", "skills"])
    if explicit and len(explicit) <= 160 and _looks_like_headline(explicit, user):
        return explicit

    lines = _get_lines(text)

    for index, line in enumerate(lines[:25]):
        if user.full_name.lower() in line.lower():
            window = lines[index + 1:index + 6]
            for candidate in window:
                if _looks_like_headline(candidate, user):
                    return candidate[:160]

    summary_idx = next((i for i, line in enumerate(lines[:40]) if line.lower() == "summary"), None)
    if summary_idx is not None:
        before_summary = lines[max(0, summary_idx - 5):summary_idx]
        for candidate in before_summary:
            if _looks_like_headline(candidate, user):
                return candidate[:160]
    return None


def _extract_summary(text: str) -> str | None:
    lines = _get_lines(text)
    for index, line in enumerate(lines):
        if line.lower() == "summary":
            collected = []
            for candidate in lines[index + 1:]:
                normalized = candidate.lower().strip(" :")
                if normalized in SECTION_BOUNDARIES or normalized.startswith("experience") or normalized.startswith("education") or normalized.startswith("projects"):
                    break
                if any(token in normalized for token in ["technologies used", "role performed", "description :", "role :"]):
                    break
                collected.append(candidate)
                if len(" ".join(collected)) >= 700:
                    break
            summary = " ".join(collected).strip()
            if summary and not _is_noise_text(summary):
                return summary[:700]
    return None


def _extract_education_name(text: str) -> str | None:
    lines = _get_lines(text)
    for line in lines:
        lowered = line.lower()
        if any(keyword in lowered for keyword in EDUCATION_KEYWORDS):
            name = re.split(r"\bBachelor|\bMaster|\bB\.Tech|\bBTech|\bGPA|\b20\d{2}", line, maxsplit=1)[0].strip(" ,-|")
            if name:
                return name[:160]
    return None


def _dedupe_skills(values: list[str]) -> list[str]:
    seen = set()
    cleaned = []
    for value in values:
        item = re.sub(r"\s+", " ", value).strip(" -|,;")
        normalized = item.lower()
        if normalized == "data":
            continue
        if not item or normalized in seen or normalized in BAD_SKILL_TOKENS:
            continue
        if any(phrase in normalized for phrase in BAD_PHRASES):
            continue
        if 2 <= len(item) <= 40 and any(ch.isalpha() for ch in item):
            seen.add(normalized)
            cleaned.append(item)
    return cleaned


def _split_role_and_skills(headline: str | None) -> tuple[str | None, list[str]]:
    if not headline:
        return None, []

    normalized_headline = re.sub(r"\s+", " ", headline).strip(" |")
    normalized_headline = normalized_headline.replace("Data Visualization", "__DATA_VISUALIZATION__")
    normalized_headline = normalized_headline.replace("Machine Learning", "__MACHINE_LEARNING__")
    segments = [segment.strip(" -") for segment in re.split(r"\|", normalized_headline) if segment.strip()]
    if not segments:
        return normalized_headline[:160], []

    primary_role = segments[0].replace("__DATA_VISUALIZATION__", "Data Visualization").replace("__MACHINE_LEARNING__", "Machine Learning")[:160]
    extra_skills: list[str] = []
    for segment in segments[1:]:
        segment = segment.replace("__DATA_VISUALIZATION__", "Data Visualization").replace("__MACHINE_LEARNING__", "Machine Learning")
        segment_lower = segment.lower()
        if any(marker in segment_lower for marker in ["turning", "building", "open to", "portfolio", "insights"]):
            continue
        for part in re.split(r"\u2022|,|/", segment):
            token = re.sub(r"\s+", " ", part).strip(" -")
            token_lower = token.lower()
            if not token:
                continue
            if token_lower in ROLE_STOPWORDS or token_lower in {"data visualization", "machine learning"} or len(token.split()) <= 4:
                extra_skills.append(token)

    role_words = {token for token in re.split(r"[^a-zA-Z+]+", primary_role.lower()) if token}
    if not (role_words & ROLE_SIGNAL_WORDS) and len(segments) > 1:
        primary_role = primary_role[:160]

    return primary_role, _dedupe_skills(extra_skills)


def build_profile_import_preview(content: bytes, filename: str, user: User) -> LinkedInProfileDraftResponse:
    extension = Path(filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please upload your LinkedIn profile PDF only.")

    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Profile document too large")

    settings.upload_path.mkdir(parents=True, exist_ok=True)
    draft_id = f"linkedin_profile_draft_{user.id}_{uuid4().hex}"
    file_path = settings.upload_path / f"{draft_id}{extension}"
    file_path.write_bytes(content)

    text = _extract_pdf_text(content)
    if not text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not extract usable LinkedIn profile text from this PDF. Try another LinkedIn profile PDF export.")

    about = _extract_summary(text)
    raw_headline = _extract_headline(text, user)
    primary_role, headline_skills = _split_role_and_skills(raw_headline)
    skills = _dedupe_skills(headline_skills + _extract_skills(text))
    education_name = _extract_education_name(text)

    return LinkedInProfileDraftResponse(
        draft_id=draft_id,
        headline=raw_headline,
        primary_role=primary_role,
        current_education=education_name,
        about=about,
        skills=skills,
    )


def save_profile_import(db: Session, user: User, payload: LinkedInProfileSaveRequest) -> LinkedInProfileImportResponse:
    draft_path = settings.upload_path / f"{payload.draft_id}.pdf"
    if not draft_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Import draft not found. Please upload the PDF again.")

    clean_role = _sanitize_text(payload.primary_role or "")[:160] or None
    clean_education = _sanitize_text(payload.current_education or "")[:220] or None
    clean_about = _sanitize_text(payload.about or "")[:1200] or None
    clean_skills = _dedupe_skills(payload.skills)

    final_path = settings.upload_path / f"linkedin_profile_{user.id}_{uuid4().hex}.pdf"
    draft_path.replace(final_path)

    user.primary_role = clean_role
    user.current_company = None
    user.current_education = clean_education
    user.headline = clean_role or clean_education or user.headline or "LinkedIn Personal Brand Builder"
    user.linkedin_about = clean_about
    user.linkedin_skills = "|".join(clean_skills)
    user.linkedin_profile_document_uploaded = True
    user.linkedin_profile_document_path = str(final_path)

    db.add(user)
    db.commit()
    db.refresh(user)

    return LinkedInProfileImportResponse(
        message="LinkedIn profile imported successfully.",
        headline=user.headline,
        primary_role=user.primary_role,
        current_company=None,
        current_education=user.current_education,
        about=user.linkedin_about,
        skills=clean_skills,
    )


async def import_linkedin_profile_document(db: Session, user: User, file: UploadFile) -> LinkedInProfileImportResponse:
    content = await file.read()
    preview = build_profile_import_preview(content, file.filename or "", user)
    return LinkedInProfileImportResponse(
        message="Preview generated. Review and save the extracted fields.",
        headline=preview.headline,
        primary_role=preview.primary_role,
        current_company=None,
        current_education=preview.current_education,
        about=preview.about,
        skills=preview.skills,
    )
