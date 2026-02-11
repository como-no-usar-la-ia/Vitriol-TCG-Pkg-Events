"""Ingest domain events."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..envelope import BusinessEventEnvelope
from ..types import IngestionSource


class IngestAcceptedPayload(BaseModel):
    """Payload for evt.ingest.accepted.v1."""

    model_config = ConfigDict(frozen=True)

    batch_id: UUID
    """Unique identifier for this ingestion batch"""

    source: IngestionSource
    """Source of the ingestion"""

    item_count: int
    """Number of items accepted for processing"""

    accepted_at: datetime
    """When the batch was accepted"""

    @field_validator("item_count")
    @classmethod
    def validate_item_count(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("item_count must be positive")
        return v


class IngestAcceptedEvent(BusinessEventEnvelope):
    """Event emitted when an ingestion batch is accepted.

    Event type: evt.ingest.accepted.v1

    Emitted by: Ingest Service
    Consumed by: Catalog Service

    This event indicates that a batch of cards has been validated
    and accepted for processing. The Catalog Service should start
    resolving the cards.
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        user_id: str,
        correlation_id: str,
        idempotency_key: str,
        batch_id: UUID,
        source: IngestionSource,
        item_count: int,
    ) -> "IngestAcceptedEvent":
        """Factory method to create an IngestAcceptedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.ingest.accepted.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="ingest-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "batch_id": str(batch_id),
                "source": str(source.value),  # Serialize enum as string
                "item_count": item_count,
                "accepted_at": occurred_at.isoformat(),
            },
        )


class IngestFailedPayload(BaseModel):
    """Payload for evt.ingest.failed.v1."""

    model_config = ConfigDict(frozen=True)

    batch_id: UUID
    """Unique identifier for the failed batch"""

    source: IngestionSource
    """Source of the ingestion"""

    error_code: str
    """Error code for categorization"""

    error_message: str
    """Human-readable error message"""

    failed_at: datetime
    """When the failure occurred"""


class IngestFailedEvent(BusinessEventEnvelope):
    """Event emitted when an ingestion batch fails validation.

    Event type: evt.ingest.failed.v1

    Emitted by: Ingest Service
    Consumed by: BFF (to notify user)

    This event indicates that a batch of cards failed validation
    and will not be processed.
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        user_id: str,
        correlation_id: str,
        idempotency_key: str,
        batch_id: UUID,
        source: IngestionSource,
        error_code: str,
        error_message: str,
    ) -> "IngestFailedEvent":
        """Factory method to create an IngestFailedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.ingest.failed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="ingest-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "batch_id": str(batch_id),
                "source": source.value,
                "error_code": error_code,
                "error_message": error_message,
                "failed_at": occurred_at.isoformat(),
            },
        )
