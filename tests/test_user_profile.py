
from job_search_agent.models.user_profile import (
    Education,
    Experience,
    UserProfile,
)


def test_create_user_profile():
    profile = UserProfile(
        user_id="user-001",
        full_name="Test User",
        email="test@example.com",
    )

    assert profile.user_id == "user-001"
    assert profile.full_name == "Test User"
    assert profile.email == "test@example.com"
    assert profile.education == []
    assert profile.experience == []
    assert profile.technical_skills == []


def test_create_education():
    education = Education(
        institution="Example University",
        degree="Bachelor's Degree",
        field_of_study="Computer Engineering",
        gpa="3.10/4.00",
    )

    assert education.institution == "Example University"
    assert education.gpa == "3.10/4.00"


def test_create_experience():
    experience = Experience(
        company="Example Company",
        position="AI Intern",
        description="Worked on machine learning projects.",
        is_current=False,
    )

    assert experience.company == "Example Company"
    assert experience.position == "AI Intern"
    assert experience.is_current is False


def test_user_profiles_have_independent_lists():
    first_user = UserProfile(
        user_id="user-001",
        full_name="User One",
        email="one@example.com",
    )

    second_user = UserProfile(
        user_id="user-002",
        full_name="User Two",
        email="two@example.com",
    )

    first_user.technical_skills.append("Python")

    assert first_user.technical_skills == ["Python"]
    assert second_user.technical_skills == []
