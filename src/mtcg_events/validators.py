"""Custom validators for MTCG events."""

import re
from typing import Any


# Pattern for event_type: (cmd|evt|sys).[domain].[action].v[n]
EVENT_TYPE_PATTERN = re.compile(
    r"^(cmd|evt|sys)\.[a-z_]+\.[a-z_]+\.v\d+$"
)


def validate_event_type(value: str) -> str:
    """Validate that event_type follows the naming convention.

    Pattern: (cmd|evt|sys).[domain].[action].v[n]
    Examples:
        - cmd.ingest.submit.v1
        - evt.catalog.resolved.v1
        - sys.health.check.v1
    """
    if not EVENT_TYPE_PATTERN.match(value):
        raise ValueError(
            f"event_type must match pattern (cmd|evt|sys).[domain].[action].v[n], "
            f"got: {value}"
        )
    return value


def validate_non_empty_string(value: str, field_name: str = "field") -> str:
    """Validate that a string is not empty or whitespace only."""
    if not value or not value.strip():
        raise ValueError(f"{field_name} must not be empty")
    return value


def validate_positive_int(value: int, field_name: str = "field") -> int:
    """Validate that an integer is positive."""
    if value <= 0:
        raise ValueError(f"{field_name} must be positive, got: {value}")
    return value


def validate_non_negative_int(value: int, field_name: str = "field") -> int:
    """Validate that an integer is non-negative."""
    if value < 0:
        raise ValueError(f"{field_name} must be non-negative, got: {value}")
    return value


def extract_event_parts(event_type: str) -> dict[str, Any]:
    """Extract components from a validated event_type.

    Returns:
        dict with keys: category, domain, action, version
    """
    parts = event_type.split(".")
    return {
        "category": parts[0],  # cmd, evt, or sys
        "domain": parts[1],
        "action": parts[2],
        "version": int(parts[3][1:]),  # Remove 'v' prefix
    }
