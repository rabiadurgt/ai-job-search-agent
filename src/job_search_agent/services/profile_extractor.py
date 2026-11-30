
"""Extracts structured user profile information from CV text."""

import json
import re

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.models.user_profile import (
    Certification,
    Education,
    Experience,
    Project,
    Publication,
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
You are a precise CV information extraction assistant.

Extract information ONLY from the CV text below.
Never invent, assume, improve, or complete missing information.
Preserve original job titles, company names, project names and dates.
If information is unavailable, use null or an empty list.
Return only valid JSON. Do not include Markdown or explanations.

IMPORTANT RULES:

FULL NAME:
- The candidate's full name is usually located at the very beginning of the CV.
- Always check the first 10 lines of the CV for the candidate's name.
- Extract the name even if it is written in uppercase, bold, or Markdown formatting.
- Remove surrounding formatting characters and extra whitespace.
- Never use job titles, company names, or email addresses as the full name.
- If a name is explicitly present in the CV header, you MUST extract it.

GENERAL:
- Extract every relevant piece of information from the CV.
- Do not omit information that is explicitly present.
- Never invent, assume, or complete missing information.
- Preserve original wording, names, dates, and numerical values.
- Return null only when information is genuinely unavailable.

SUMMARY:
- Preserve the candidate's professional summary.
- Do not return null if a summary exists in the CV.
- Keep the summary as a plain string.

LOCATION:
- Location must always be a single plain text string.
- Never return location as a JSON array.
- Preserve all listed locations, including multiple cities or regions.
- Preserve relocation preferences separately in is_open_to_relocation.
- Do not infer a current location from a job or education location.

EDUCATION:
- Extract institution, degree, field of study, graduation year, and GPA.
- Keep degree and field_of_study separate.
- For example, "B.Sc. in Computer Engineering" means:
  degree: "B.Sc."
  field_of_study: "Computer Engineering"
- If the CV says "Graduated in 2026", set end_date to "2026".
- Do not invent a start date.

EXPERIENCE:
- Extract every work experience.
- Preserve the complete description, including all bullet points.
- Preserve company names, job titles, and dates.

PROJECTS:
- Extract every project separately.
- Preserve the complete project description.
- Extract only technologies explicitly used in that specific project.
- Never use technical skill category names as project technologies.
- Do not copy the entire CV skills list into a project's technologies.
- Preserve a project URL only if an actual URL is present in the CV text.
- If only the word "GitHub" appears without its URL, use null.

ACHIEVEMENTS:
- Extract competition rankings, finalist results, awards, and research leadership.
- Include undergraduate research project leadership when explicitly stated.
- Extract competition names and results exactly as written in the CV.
- Each achievement must be a plain text string.
- Do not omit achievements because they are also mentioned in another CV section.
- Never assume an award, ranking, or leadership role that is not explicitly stated.

TECHNICAL SKILLS:
- Return individual technical skills only.
- Never include category headings such as "AI Engineering".
- Do not combine multiple skills into one item.
- Do not omit skills explicitly listed in the CV.
- Return a flat list of strings.

CERTIFICATIONS AND PUBLICATIONS:
- Extract every certification separately.
- Each individual course or certificate must be a separate JSON object.
- Never combine multiple certifications into one name.
- Preserve the exact certification names and provider.
- Extract every publication separately.
- Preserve publication title, source, and date.
- Use null when provider, source, date, or URL is not explicitly available.
- Never infer missing certification or publication details.

LANGUAGES:
- Return languages as a JSON object.
- Use language names as keys and explicitly stated proficiency levels as values.
- Do not infer or estimate proficiency levels.
- If a language is listed without a proficiency level, use "Not specified".
- If no languages are listed, return an empty object.

Use exactly this JSON structure:

{{
    "full_name": null,
    "location": null,
    "professional_summary": null,
    "is_open_to_relocation": null,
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
    "projects": [
        {{
            "name": "",
            "description": "",
            "technologies": [],
            "url": null
        }}
    ],
    "certifications": [
        {{
            "name": "",
            "provider": null,
            "issue_date": null,
            "credential_url": null
        }}
    ],
    "publications": [
        {{
            "title": "",
            "source": null,
            "publication_date": null,
            "url": null
        }}
    ],
    "achievements": [],
    "technical_skills": [],
    "languages": {{}},
    "portfolio_url": null,
    "linkedin_url": null,
    "github_url": null
}}

Use empty arrays when no information exists.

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
    def _normalize_skills(skills: list | dict) -> list[str]:
        """Convert categorized or combined skills into a flat list."""

        if isinstance(skills, dict):
            values = [
                skill
                for category_skills in skills.values()
                for skill in (
                    category_skills
                    if isinstance(category_skills, list)
                    else [category_skills]
                )
            ]
        elif isinstance(skills, list):
            values = skills
        else:
            raise ApplicationError("Invalid technical skills format.")

        known_categories = {
            "programming & data",
            "ai engineering",
            "machine learning",
            "data science",
            "llm & generative ai",
            "tools & technologies",
        }
        normalized = []
        seen = set()

        for value in values:
            if not isinstance(value, str):
                continue

            # Remove only known category prefixes.
            if ":" in value:
                prefix, remainder = value.split(":", 1)



                if prefix.strip().casefold() in known_categories:
                    value = remainder

            # Split combined skill strings into individual skills.
            for skill in re.split(r"[,;]", value):
                skill = skill.strip()

                if skill and skill.casefold() not in seen:
                    normalized.append(skill)
                    seen.add(skill.casefold())

        return normalized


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

        # Validate structured list fields.
        list_fields = [
            "education",
            "experience",
            "projects",
            "certifications",
            "publications",
        ]

        for field_name in list_fields:
            value = data.get(field_name, [])

            if not isinstance(value, list):
                raise ApplicationError(
                    f"Invalid {field_name} format. Expected a list."
                )

            if not all(isinstance(item, dict) for item in value):
                raise ApplicationError(
                    f"Invalid {field_name} items. Expected dictionaries."
                )

        # Build structured profile objects.
        try:
            education = [
                Education(**item)
                for item in data.get("education", [])
            ]
            experience = [
                Experience(**item)
                for item in data.get("experience", [])
            ]
            projects = [
                Project(**item)
                for item in data.get("projects", [])
            ]
            certifications = [
                Certification(**item)
                for item in data.get("certifications", [])
            ]
            publications = [
                Publication(**item)
                for item in data.get("publications", [])
            ]
        except (TypeError, ValueError) as exc:
            raise ApplicationError(
                f"Invalid structured profile data: {exc}"
            ) from exc

        # Normalize technical skills.
        skills = ProfileExtractor._normalize_skills(
            data.get("technical_skills", [])
        )

        # Validate languages.
        languages = data.get("languages", {})

        if not isinstance(languages, dict):
            raise ApplicationError("Invalid languages format.")

        if not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in languages.items()
        ):
            raise ApplicationError(
                "Language names and levels must be strings."
            )

        # Validate achievements.
        achievements = data.get("achievements", [])

        if not isinstance(achievements, list):
            raise ApplicationError(
                "Invalid achievements format. Expected a list."
            )

        if not all(isinstance(item, str) for item in achievements):
            raise ApplicationError(
                "Invalid achievement items. Expected strings."
            )

        achievements = [
            item.strip()
            for item in achievements
            if item.strip()
        ]

        # Validate relocation preference.
        relocation = data.get("is_open_to_relocation")

        if relocation is not None and not isinstance(relocation, bool):
            raise ApplicationError(
                "Invalid relocation preference format."
            )

        return UserProfile(
            user_id=user_id,
            full_name=full_name.strip(),
            email=email,
            location=data.get("location"),
            professional_summary=data.get("professional_summary"),
            education=education,
            experience=experience,
            projects=projects,
            certifications=certifications,
            publications=publications,
            achievements=achievements,
            technical_skills=skills,
            languages=languages,
            portfolio_url=data.get("portfolio_url"),
            linkedin_url=data.get("linkedin_url"),
            github_url=data.get("github_url"),
            is_open_to_relocation=relocation,
        )
