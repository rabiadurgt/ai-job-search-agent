
"""Orchestrates CV parsing and user profile extraction."""

from pathlib import Path

from job_search_agent.models.user_profile import UserProfile
from job_search_agent.services.cv_parser import extract_cv_text
from job_search_agent.services.profile_extractor import ProfileExtractor


class ProfileService:
    """Coordinates CV text extraction and profile creation."""

    def __init__(
        self,
        profile_extractor: ProfileExtractor | None = None,
    ) -> None:
        self.profile_extractor = (
            profile_extractor or ProfileExtractor()
        )

    def extract_profile_from_file(
        self,
        file_path: str | Path,
        user_id: str,
        email: str,
    ) -> UserProfile:
        """Extract a user profile directly from a CV file."""

        cv_text = extract_cv_text(file_path)

        return self.profile_extractor.extract_profile(
            cv_text=cv_text,
            user_id=user_id,
            email=email,
        )
