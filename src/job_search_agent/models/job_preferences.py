
"""Job search preferences data model."""

from dataclasses import dataclass, field


@dataclass
class JobPreferences:
    """Stores a user's job search preferences."""

    target_positions: list[str] = field(default_factory=list)
    employment_types: list[str] = field(default_factory=list)
    work_models: list[str] = field(default_factory=list)
    preferred_locations: list[str] = field(default_factory=list)
    excluded_locations: list[str] = field(default_factory=list)
    preferred_industries: list[str] = field(default_factory=list)
    preferred_languages: list[str] = field(default_factory=list)
    minimum_experience_level: str | None = None
    include_internships: bool = True
    include_graduate_programs: bool = True
    include_full_time: bool = True
    include_part_time: bool = False
    notify_by_email: bool = True
    minimum_match_score: int = 60
