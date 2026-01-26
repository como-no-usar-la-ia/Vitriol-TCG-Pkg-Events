"""Vector indexer domain events."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..envelope import BusinessEventEnvelope


class VectorIndexedEvent(BusinessEventEnvelope):
    """Event emitted when a card is successfully indexed with embeddings.

    Event type: evt.vector.indexed.v1

    Emitted by: Vector Indexer Service
    Consumed by: Search Service (to enable semantic search)

    This event indicates that a card's embeddings have been generated
    and stored in pgvector for semantic search.
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        catalog_card_id: str,
        card_name: str,
        embedding_model: str,
        embedding_dimensions: int,
    ) -> "VectorIndexedEvent":
        """Factory method to create a VectorIndexedEvent.

        Note: user_id is None because vector indexing is at catalog level,
        not per-user.
        """
        return cls(
            event_id=event_id,
            event_type="evt.vector.indexed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="vector-indexer",
            tenant_id=tenant_id,
            user_id=None,  # Catalog-level indexing
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "catalog_card_id": catalog_card_id,
                "card_name": card_name,
                "embedding_model": embedding_model,
                "embedding_dimensions": embedding_dimensions,
                "indexed_at": occurred_at.isoformat(),
            },
        )


class VectorFailedEvent(BusinessEventEnvelope):
    """Event emitted when vector indexing fails.

    Event type: evt.vector.failed.v1

    Emitted by: Vector Indexer Service
    Consumed by: Monitoring, potential retry logic

    This event indicates that embedding generation failed for a card.
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        catalog_card_id: str,
        card_name: str,
        error_code: str,
        error_message: str,
        retry_count: int = 0,
    ) -> "VectorFailedEvent":
        """Factory method to create a VectorFailedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.vector.failed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="vector-indexer",
            tenant_id=tenant_id,
            user_id=None,  # Catalog-level indexing
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "catalog_card_id": catalog_card_id,
                "card_name": card_name,
                "error_code": error_code,
                "error_message": error_message,
                "retry_count": retry_count,
                "failed_at": occurred_at.isoformat(),
            },
        )
