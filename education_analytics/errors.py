"""Typed errors for the platform."""

class AnalyticsError(Exception):
    """Base error for all platform failures."""

class ValidationError(AnalyticsError, ValueError):
    """Raised when caller-supplied data fails validation."""

class NotFoundError(AnalyticsError, LookupError):
    """Raised when a referenced record does not exist."""

class DuplicateError(AnalyticsError):
    """Raised when creating a record whose identifier already exists."""

class PersistenceError(AnalyticsError):
    """Raised when saving or loading persisted state fails."""
