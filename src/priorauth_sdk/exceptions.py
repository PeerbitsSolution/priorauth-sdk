"""Package-specific exceptions."""

from __future__ import annotations

from .models import ValidationIssue


class PriorAuthError(ValueError):
    """Base error raised by priorauth-sdk."""


class PriorAuthValidationError(PriorAuthError):
    """Raised when a request cannot produce a structurally valid Bundle."""

    def __init__(self, issues: tuple[ValidationIssue, ...]) -> None:
        self.issues = issues
        summary = "; ".join(f"{issue.path}: {issue.message}" for issue in issues)
        super().__init__(summary)


class PriorAuthParseError(PriorAuthError):
    """Raised when a response does not contain a supported PAS decision."""

