
from unittest.mock import MagicMock

import pytest

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.models.user_profile import UserProfile
from job_search_agent.services.profile_extractor import ProfileExtractor


@pytest.fixture
def mock_ollama():
    return MagicMock()


@pytest.fixture
def extractor(mock_ollama):
    return ProfileExtractor(ollama_service=mock_ollama)


def test_extract_profile_success(extractor, mock_ollama):
    mock_ollama.generate_response.return_value = """
    {
        "full_name": "Rabia Durgut",
        "location": "Muğla, Türkiye",
        "professional_summary": "Computer Engineering graduate",
        "education": [
            {
                "institution": "Afyon Kocatepe University",
                "degree": "Bachelor",
                "field_of_study": "Computer Engineering",
                "start_date": "2021",
                "end_date": "2026",
                "gpa": "3.10/4.00"
            }
        ],
        "experience": [],
        "technical_skills": ["Python", "SQL"],
        "languages": {"English": "B1"},
        "portfolio_url": null,
        "linkedin_url": null,
        "github_url": null
    }
    """

    profile = extractor.extract_profile(
        cv_text="Sample CV text",
        user_id="user-123",
        email="rabia@example.com",
    )

    assert isinstance(profile, UserProfile)
    assert profile.full_name == "Rabia Durgut"
    assert profile.email == "rabia@example.com"
    assert profile.user_id == "user-123"
    assert profile.technical_skills == ["Python", "SQL"]
    assert len(profile.education) == 1
    assert profile.education[0].institution == "Afyon Kocatepe University"


def test_extract_profile_with_empty_cv(extractor):
    with pytest.raises(ApplicationError, match="CV text cannot be empty"):
        extractor.extract_profile("", "user-123", "rabia@example.com")


def test_extract_profile_with_missing_account_data(extractor):
    with pytest.raises(ApplicationError, match="User ID and email are required"):
        extractor.extract_profile("Sample CV", "", "rabia@example.com")


def test_extract_profile_with_invalid_json(extractor, mock_ollama):
    mock_ollama.generate_response.return_value = "This is not JSON."

    with pytest.raises(ApplicationError, match="valid JSON"):
        extractor.extract_profile(
            "Sample CV",
            "user-123",
            "rabia@example.com",
        )


def test_extract_profile_with_missing_full_name(extractor, mock_ollama):
    mock_ollama.generate_response.return_value = """
    {
        "full_name": null,
        "education": [],
        "experience": [],
        "technical_skills": [],
        "languages": {}
    }
    """

    with pytest.raises(ApplicationError, match="valid full name"):
        extractor.extract_profile(
            "Sample CV",
            "user-123",
            "rabia@example.com",
        )
