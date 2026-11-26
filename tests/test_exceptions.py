import pytest

from job_search_agent.core.exceptions import (
    ApplicationError,
    ConfigurationError,
    DiscoveryError,
    EmailError,
    JobSearchAgentError,
    MatchingError,
)


def test_all_custom_exceptions_inherit_from_base():
    exception_classes = [
        ConfigurationError,
        DiscoveryError,
        MatchingError,
        ApplicationError,
        EmailError,
    ]

    for exception_class in exception_classes:
        assert issubclass(exception_class, JobSearchAgentError)


@pytest.mark.parametrize(
    "exception_class",
    [
        ConfigurationError,
        DiscoveryError,
        MatchingError,
        ApplicationError,
        EmailError,
    ],
)
def test_custom_exception_can_be_raised_and_caught(exception_class):
    with pytest.raises(JobSearchAgentError):
        raise exception_class("Test error")