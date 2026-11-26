"""Application data models."""

from job_search_agent.models.job_preferences import JobPreferences
from job_search_agent.models.user_profile import (
    Education,
    Experience,
    UserProfile,
)

__all__ = [
    "Education",
    "Experience",
    "JobPreferences",
    "UserProfile",
]