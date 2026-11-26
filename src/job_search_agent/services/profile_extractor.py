
"""Extracts structured user profile information from CV text."""

import json
import re

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.models.user_profile import (
    Education,
    Experience,
    UserProfile,
)
from job_search_agent.services.ollama_service import OllamaService


class ProfileExtractor:
    """Converts CV text into a structured user profile using an LLM."""

    def __init__(self, ollama_service: OllamaService | None = None) -> None:
        self.ollama_service = ollama_service or OllamaService()

    def extract_profile(
        self,
        cv_text: str,
        user_id: str,
        email: str,
    ) -> UserProfile:
        """Extract profile information and create a UserProfile."""

        if not cv_text.strip():
            raise ApplicationError("CV text cannot be empty.")

        if not user_id.strip() or not email.strip():
            raise ApplicationError("User ID and email are required.")

        prompt = f"""
You are a structured CV information extraction assistant.

Extract information only from the CV text provided below.
Do not invent, assume, or complete missing information.
If a field is unavailable, use null or an empty list.
Return only valid JSON. Do not include Markdown or explanations.

Use exactly this JSON structure:

{{
    "full_name": null,
    "location": null,
    "professional_summary": null,
    "education": [
        {{
            "institution": "",
            "degree": "",
            "field_of_study": "",
            "start_date": null,
            "end_date": null,
            "gpa": null
        }}
    ],
    "experience": [
        {{
            "company": "",
            "position": "",
            "description": "",
            "start_date": null,
            "end_date": null,
            "is_current": false
        }}
    ],
    "technical_skills": [],
    "languages": {{}},
    "portfolio_url": null,
    "linkedin_url": null,
    "github_url": null
}}

For education and experience, use empty arrays when no information exists.
For languages, use an object whose keys are language names and values are
the proficiency levels explicitly stated in the CV.
Do not infer proficiency levels.

CV TEXT:
<cv>
{cv_text}
</cv>
"""

        try:
            response = self.ollama_service.generate_response(prompt)
            data = self._parse_response(response)
            return self._build_profile(data, user_id, email)

        except ApplicationError:
            raise
        except Exception as exc:
            raise ApplicationError(
                f"Failed to extract user profile: {exc}"
            ) from exc

    @staticmethod
    def _parse_response(response: str) -> dict:
        """Parse JSON returned by the language model."""

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", response, re.DOTALL)

            if not match:
                raise ApplicationError(
                    "The model did not return valid JSON."
                )

            try:
                data = json.loads(match.group())
            except json.JSONDecodeError as exc:
                raise ApplicationError(
                    "The model returned invalid JSON."
                ) from exc

        if not isinstance(data, dict):
            raise ApplicationError("The model response must be a JSON object.")

        return data

    @staticmethod
    def _build_profile(
        data: dict,
        user_id: str,
        email: str,
    ) -> UserProfile:
        """Validate extracted data and create a UserProfile."""

        full_name = data.get("full_name")

        if not isinstance(full_name, str) or not full_name.strip():
            raise ApplicationError(
                "The CV does not contain a valid full name."
            )

        education = [
            Education(**item)
            for item in data.get("education", [])
        ]

        experience = [
            Experience(**item)
            for item in data.get("experience", [])
        ]

        skills = data.get("technical_skills", [])
        languages = data.get("languages", {})

        if not isinstance(skills, list) or not all(
            isinstance(skill, str) for skill in skills
        ):
            raise ApplicationError("Invalid technical skills format.")

        if not isinstance(languages, dict):
            raise ApplicationError("Invalid languages format.")

        return UserProfile(
            user_id=user_id,
            full_name=full_name.strip(),
            email=email,
            location=data.get("location"),
            professional_summary=data.get("professional_summary"),
            education=education,
            experience=experience,
            technical_skills=skills,
            languages=languages,
            portfolio_url=data.get("portfolio_url"),
            linkedin_url=data.get("linkedin_url"),
            github_url=data.get("github_url"),
        )
