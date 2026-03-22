import shutil
from pathlib import Path
from uuid import uuid4

from app.models.user import User
from app.schemas.user import LinkedInProfileSaveRequest
from app.services import linkedin_profile_import as service


class DummySession:
    def add(self, obj):
        self.obj = obj

    def commit(self):
        return None

    def refresh(self, obj):
        return None


def _make_workspace_tmpdir() -> Path:
    path = Path("backend/uploads/test_tmp") / uuid4().hex
    path.mkdir(parents=True, exist_ok=True)
    return path


def test_build_profile_import_preview_extracts_clean_fields(monkeypatch):
    sample_text = """
Varun Choursiya
Data Science & Analytics Enthusiast | Python | SQL | Machine Learning | Data Visualization
Summary
I am a passionate Computer Science student focused on data science and analytics.
Top Skills
TensorFlow
Streamlit
Machine Learning
Education
Sushila Devi Bansal College of Engineering Bachelor of Technology (B.Tech)
""".strip()

    user = User(id=7, full_name="Varun Choursiya", email="varun@example.com", hashed_password="x")
    tmpdir = _make_workspace_tmpdir()

    try:
        monkeypatch.setattr(service.settings, "upload_dir", str(tmpdir))
        monkeypatch.setattr(service, "_extract_pdf_text", lambda content: sample_text)
        draft = service.build_profile_import_preview(b"fake-pdf", "Profile.pdf", user)

        assert draft.primary_role == "Data Science & Analytics Enthusiast"
        assert draft.current_education == "Sushila Devi Bansal College of Engineering"
        assert "TensorFlow" in draft.skills
        assert "Streamlit" in draft.skills
        assert "Machine Learning" in draft.skills
        assert draft.about and "passionate Computer Science student".lower() in draft.about.lower()
        assert Path(tmpdir, f"{draft.draft_id}.pdf").exists()
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_save_profile_import_persists_reviewed_values(monkeypatch):
    user = User(id=11, full_name="Varun Choursiya", email="varun@example.com", hashed_password="x")
    payload = LinkedInProfileSaveRequest(
        draft_id="linkedin_profile_draft_11_demo",
        primary_role="Data Science & Analytics Enthusiast",
        current_education="Sushila Devi Bansal College of Engineering",
        about="Focused on building data-driven products.",
        skills=["Python", "SQL", "Machine Learning"],
    )
    tmpdir = _make_workspace_tmpdir()

    try:
        monkeypatch.setattr(service.settings, "upload_dir", str(tmpdir))
        draft_path = Path(tmpdir, f"{payload.draft_id}.pdf")
        draft_path.write_bytes(b"draft")

        response = service.save_profile_import(DummySession(), user, payload)

        assert response.primary_role == "Data Science & Analytics Enthusiast"
        assert response.current_education == "Sushila Devi Bansal College of Engineering"
        assert response.skills == ["Python", "SQL", "Machine Learning"]
        assert user.linkedin_profile_document_uploaded is True
        assert user.linkedin_profile_document_path
        assert Path(user.linkedin_profile_document_path).exists()
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
