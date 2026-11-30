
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


def test_normalize_categorized_skills():
    skills = [
        "LLM & Generative AI: LLMs, RAG, FAISS",
        "Programming & Data: Python, SQL, PostgreSQL",
    ]

    result = ProfileExtractor._normalize_skills(skills)

    assert result == [
        "LLMs",
        "RAG",
        "FAISS",
        "Python",
        "SQL",
        "PostgreSQL",
    ]


def test_normalize_skills_removes_duplicates():
    skills = ["Python", "SQL", "python", "Python"]

    result = ProfileExtractor._normalize_skills(skills)

    assert result == ["Python", "SQL"]


def test_normalize_skills_with_dictionary():
    skills = {
        "Programming": ["Python", "SQL"],
        "Machine Learning": ["XGBoost", "LightGBM"],
    }

    result = ProfileExtractor._normalize_skills(skills)

    assert result == ["Python", "SQL", "XGBoost", "LightGBM"]


def test_extract_profile_with_projects_and_certifications(
    extractor,
    mock_ollama,
):
    mock_ollama.generate_response.return_value = """
    {
        "full_name": "Rabia Durgut",
        "education": [],
        "experience": [],
        "projects": [
            {
                "name": "CreditGuard-AI",
                "description": "Credit risk and decision intelligence platform",
                "technologies": ["Python", "LightGBM", "FastAPI"],
                "url": "https://github.com/rabiadurgt/creditguard-ai"
            }
        ],
        "certifications": [
            {
                "name": "Machine Learning with Python",
                "provider": "BTK Akademi",
                "issue_date": null,
                "credential_url": null
            }
        ],
        "publications": [
            {
                "title": "AI Usage During Presentations",
                "source": "DADA Journal",
                "publication_date": "2025",
                "url": null
            }
        ],
        "achievements": ["TÜBİTAK 2209-A Project Lead"],
        "technical_skills": ["Python", "SQL"],
        "languages": {"English": "B1"},
        "is_open_to_relocation": true
    }
    """

    profile = extractor.extract_profile(
        cv_text="Sample CV",
        user_id="user-123",
        email="rabia@example.com",
    )

    assert len(profile.projects) == 1
    assert profile.projects[0].name == "CreditGuard-AI"
    assert "LightGBM" in profile.projects[0].technologies

    assert len(profile.certifications) == 1
    assert profile.certifications[0].provider == "BTK Akademi"

    assert len(profile.publications) == 1
    assert profile.publications[0].source == "DADA Journal"

    assert profile.achievements == ["TÜBİTAK 2209-A Project Lead"]
    assert profile.is_open_to_relocation is True


def test_extract_profile_with_unknown_relocation(
    extractor,
    mock_ollama,
):
    mock_ollama.generate_response.return_value = """
    {
        "full_name": "Rabia Durgut",
        "education": [],
        "experience": [],
        "technical_skills": [],
        "languages": {},
        "is_open_to_relocation": null
    }
    """

    profile = extractor.extract_profile(
        cv_text="Sample CV",
        user_id="user-123",
        email="rabia@example.com",
    )

    assert profile.is_open_to_relocation is None
