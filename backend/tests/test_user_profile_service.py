from app.models.post import Post
from app.models.skill import Skill
from app.models.user import User
from app.services.user import build_user_profile


def test_build_user_profile_prefers_clean_role_and_education_fallback():
    user = User(
        id=5,
        full_name="Varun Choursiya",
        email="varun@example.com",
        hashed_password="x",
        headline="(Aug 2025 - Oct 2025)",
        primary_role=None,
        current_education="Sushila Devi Bansal College of Engineering",
        linkedin_skills="Python|SQL|Machine Learning",
        linkedin_about="Focused on analytics and machine learning.",
    )
    user.skills = [Skill(name="Python", category="general", user_id=5)]
    user.posts = [Post(topic="Test", tone="professional", content="Body", hashtags="", user_id=5)]

    profile = build_user_profile(None, user)

    assert profile.headline == "Sushila Devi Bansal College of Engineering"
    assert profile.current_education == "Sushila Devi Bansal College of Engineering"
    assert profile.linkedin_skills == ["Python", "SQL", "Machine Learning"]
