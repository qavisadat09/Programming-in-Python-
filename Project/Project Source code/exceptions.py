"""Custom exceptions so the interface can show clear, specific error messages."""


class LifeLinkError(Exception):
    """Base class for all expected LifeLink errors."""


class ValidationError(LifeLinkError):
    """Raised when user input breaks a rule (empty name, age out of range, bad date...)."""


class DuplicateDonorError(LifeLinkError):
    """Raised when a donor ID is already in use."""


class DonorNotFoundError(LifeLinkError):
    """Raised when no donor matches the requested ID."""
