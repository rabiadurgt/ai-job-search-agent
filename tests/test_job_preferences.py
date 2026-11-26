
from job_search_agent.models.job_preferences import JobPreferences


def test_create_job_preferences():
    preferences = JobPreferences()

    assert preferences.target_positions == []
    assert preferences.employment_types == []
    assert preferences.work_models == []
    assert preferences.minimum_match_score == 60


def test_job_preferences_custom_values():
    preferences = JobPreferences(
        target_positions=["Junior AI Engineer", "Data Scientist"],
        employment_types=["Full-time", "Internship"],
        work_models=["Remote", "Hybrid"],
        preferred_locations=["Muğla", "İstanbul"],
        preferred_languages=["Turkish"],
        minimum_match_score=75,
    )

    assert "Junior AI Engineer" in preferences.target_positions
    assert "Full-time" in preferences.employment_types
    assert "Remote" in preferences.work_models
    assert preferences.minimum_match_score == 75


def test_job_preferences_boolean_defaults():
    preferences = JobPreferences()

    assert preferences.include_internships is True
    assert preferences.include_graduate_programs is True
    assert preferences.include_full_time is True
    assert preferences.include_part_time is False
    assert preferences.notify_by_email is True


def test_job_preferences_have_independent_lists():
    first_user = JobPreferences()
    second_user = JobPreferences()

    first_user.target_positions.append("AI Engineer")

    assert first_user.target_positions == ["AI Engineer"]
    assert second_user.target_positions == []
