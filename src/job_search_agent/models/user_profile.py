
"""User profile data models."""

from dataclasses import dataclass, field


@dataclass
class Education:
    """Represents a user's educational background."""

    institution: str
    degree: str
    field_of_study: str
    start_date: str | None = None
    end_date: str | None = None
    gpa: str | None = None


@dataclass
class Experience:
    """Represents a user's work experience."""

    company: str
    position: str
    description: str
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False


@dataclass
class UserProfile:
    """Stores the professional profile of an application user."""

    user_id: str
    full_name: str
    email: str
    location: str | None = None
    professional_summary: str | None = None
    education: list[Education] = field(default_factory=list)
    experience: list[Experience] = field(default_factory=list)
    technical_skills: list[str] = field(default_factory=list)
    languages: dict[str, str] = field(default_factory=dict)
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
