
from unittest.mock import Mock

import pytest

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.services.profile_service import ProfileService


def test_extract_profile_from_file(tmp_path, monkeypatch):
    file_path = tmp_path / "sample_cv.pdf"
    file_path.write_bytes(b"sample")

    cv_text = "Rabia Durgut\nComputer Engineering"
    expected_profile = Mock()

    extractor = Mock()
    extractor.extract_profile.return_value = expected_profile

    monkeypatch.setattr(
        "job_search_agent.services.profile_service.extract_cv_text",
        lambda path: cv_text,
    )

    service = ProfileService(profile_extractor=extractor)

    result = service.extract_profile_from_file(
        file_path=file_path,
        user_id="user-123",
        email="rabia@example.com",
    )

    assert result is expected_profile

    extractor.extract_profile.assert_called_once_with(
        cv_text=cv_text,
        user_id="user-123",
        email="rabia@example.com",
    )


def test_extract_profile_from_file_when_parser_fails(
    tmp_path,
    monkeypatch,
):
    file_path = tmp_path / "sample_cv.pdf"
    file_path.write_bytes(b"sample")

    extractor = Mock()

    def raise_parser_error(path):
        raise ApplicationError("CV file could not be parsed.")

    monkeypatch.setattr(
        "job_search_agent.services.profile_service.extract_cv_text",
        raise_parser_error,
    )

    service = ProfileService(profile_extractor=extractor)

    with pytest.raises(
        ApplicationError,
        match="CV file could not be parsed",
    ):
        service.extract_profile_from_file(
            file_path=file_path,
            user_id="user-123",
            email="rabia@example.com",
        )

    extractor.extract_profile.assert_not_called()


def test_extract_profile_from_file_when_extractor_fails(
    tmp_path,
    monkeypatch,
):
    file_path = tmp_path / "sample_cv.pdf"
    file_path.write_bytes(b"sample")

    cv_text = "Rabia Durgut\nComputer Engineering"

    extractor = Mock()
    extractor.extract_profile.side_effect = ApplicationError(
        "Profile extraction failed."
    )

    monkeypatch.setattr(
        "job_search_agent.services.profile_service.extract_cv_text",
        lambda path: cv_text,
    )

    service = ProfileService(profile_extractor=extractor)

    with pytest.raises(
        ApplicationError,
        match="Profile extraction failed",
    ):
        service.extract_profile_from_file(
            file_path=file_path,
            user_id="user-123",
            email="rabia@example.com",
        )

    extractor.extract_profile.assert_called_once()


def test_extract_profile_from_file_accepts_string_path(
    tmp_path,
    monkeypatch,
):
    file_path = tmp_path / "sample_cv.pdf"
    file_path.write_bytes(b"sample")

    cv_text = "Rabia Durgut\nComputer Engineering"
    expected_profile = Mock()

    extractor = Mock()
    extractor.extract_profile.return_value = expected_profile

    received_path = []

    def fake_extract_cv_text(path):
        received_path.append(path)
        return cv_text

    monkeypatch.setattr(
        "job_search_agent.services.profile_service.extract_cv_text",
        fake_extract_cv_text,
    )

    service = ProfileService(profile_extractor=extractor)

    result = service.extract_profile_from_file(
        file_path=str(file_path),
        user_id="user-123",
        email="rabia@example.com",
    )

    assert result is expected_profile
    assert received_path == [str(file_path)]

