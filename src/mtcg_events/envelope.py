"""Base event envelope for all MTCG events."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from .validators import validate_event_type, validate_non_empty_string


class EventEnvelope(BaseModel):
    """Base envelope for all MTCG events and commands.

    All events in the system must include these fields for:
    - Traceability (event_id, correlation_id)
    - Multi-tenancy (tenant_id, user_id)
    - Idempotence (idempotency_key)
    - Schema evolution (schema_version)

    Attributes:
        event_id: Unique identifier for this event instance
        event_type: Event type following pattern (cmd|evt|sys).[domain].[action].v[n]
        schema_version: Version of the payload schema
        occurred_at: When the event occurred (UTC)
        producer: Service that produced this event
        tenant_id: Tenant identifier for multi-tenancy
        user_id: User identifier (optional for system events)
        correlation_id: ID to correlate related events in a flow
        idempotency_key: Key for idempotent processing
        payload: Event-specific data
    """

    model_config = ConfigDict(
        frozen=True,  # Events are immutable facts
        str_strip_whitespace=True,
    )

    event_id: UUID
    event_type: str
    schema_version: int
    occurred_at: datetime
    producer: str
    tenant_id: str
    user_id: str | None = None
    correlation_id: str
    idempotency_key: str
    payload: dict[str, Any]

    @field_validator("event_type")
    @classmethod
    def validate_event_type_format(cls, v: str) -> str:
        """Validate event_type follows naming convention."""
        return validate_event_type(v)

    @field_validator("producer", "tenant_id", "correlation_id", "idempotency_key")
    @classmethod
    def validate_non_empty(cls, v: str, info) -> str:
        """Validate required string fields are not empty."""
        return validate_non_empty_string(v, info.field_name)

    @field_validator("schema_version")
    @classmethod
    def validate_schema_version(cls, v: int) -> int:
        """Validate schema_version is positive."""
        if v <= 0:
            raise ValueError("schema_version must be positive")
        return v


class CommandEnvelope(EventEnvelope):
    """Base envelope for commands.

    Commands always start with 'cmd.' in event_type.
    """

    @field_validator("event_type")
    @classmethod
    def validate_is_command(cls, v: str) -> str:
        """Validate event_type is a command."""
        v = validate_event_type(v)
        if not v.startswith("cmd."):
            raise ValueError(f"Command event_type must start with 'cmd.', got: {v}")
        return v


class BusinessEventEnvelope(EventEnvelope):
    """Base envelope for business events.

    Business events always start with 'evt.' in event_type.
    """

    @field_validator("event_type")
    @classmethod
    def validate_is_event(cls, v: str) -> str:
        """Validate event_type is a business event."""
        v = validate_event_type(v)
        if not v.startswith("evt."):
            raise ValueError(f"Business event_type must start with 'evt.', got: {v}")
        return v
