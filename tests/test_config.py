
from job_search_agent.core.config import settings


def test_app_name():
    assert settings.app_name == "AI Job Search Agent"


def test_app_version():
    assert settings.app_version == "0.1.0"


def test_environment():
    assert settings.environment == "development"


def test_timezone():
    assert settings.timezone == "Europe/Istanbul"
