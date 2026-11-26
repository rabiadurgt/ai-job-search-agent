
"""Custom application exceptions."""


class JobSearchAgentError(Exception):
    """Base exception for the application."""


class ConfigurationError(JobSearchAgentError):
    """Raised when application configuration is invalid."""


class DiscoveryError(JobSearchAgentError):
    """Raised when job discovery fails."""


class MatchingError(JobSearchAgentError):
    """Raised when job matching fails."""


class ApplicationError(JobSearchAgentError):
    """Raised when application document generation fails."""


class EmailError(JobSearchAgentError):
    """Raised when email operations fail."""
