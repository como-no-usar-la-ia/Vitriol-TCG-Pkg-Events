"""Catalog domain events."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..envelope import BusinessEventEnvelope
from ..types import ResolutionReason


class ResolvedCardInfo(BaseModel):
    """Information about a resolved card."""

    model_config = ConfigDict(frozen=True)

    catalog_item_id: str
    """Internal UUID of the catalog item (primary key in catalog_item table)"""

    catalog_card_id: str
    """External card ID in the catalog (e.g., Scryfall ID) - deprecated, use catalog_item_id"""

    name: str
    """Card name"""

    set_code: str
    """Set code (e.g., 'NEO' for Kamigawa: Neon Dynasty)"""

    set_name: str
    """Full set name"""

    collector_number: str
    """Collector number within the set"""

    tcg: str
    """TCG type (mtg, pokemon, yugioh)"""

    rarity: str | None = None
    """Card rarity"""

    image_uri: str | None = None
    """URI to card image"""


class CatalogResolvedEvent(BusinessEventEnvelope):
    """Event emitted when a card is successfully resolved.

    Event type: evt.catalog.resolved.v1

    Emitted by: Catalog Service
    Consumed by: Library Service, Vector Indexer

    This event indicates that a raw card input has been matched
    to a specific card in the catalog.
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
        item_index: int,
        raw_text: str,
        quantity: int,
        card_info: ResolvedCardInfo,
    ) -> "CatalogResolvedEvent":
        """Factory method to create a CatalogResolvedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.catalog.resolved.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="catalog-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "batch_id": str(batch_id),
                "item_index": item_index,
                "raw_text": raw_text,
                "quantity": quantity,
                "card": card_info.model_dump(),
                "resolved_at": occurred_at.isoformat(),
            },
        )


class CandidateCard(BaseModel):
    """A candidate card for ambiguous resolution."""

    model_config = ConfigDict(frozen=True)

    catalog_card_id: str
    name: str
    set_code: str
    confidence: float

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")
        return v


class CatalogUnresolvedEvent(BusinessEventEnvelope):
    """Event emitted when a card cannot be unambiguously resolved.

    Event type: evt.catalog.unresolved.v1

    Emitted by: Catalog Service
    Consumed by: BFF (to request user clarification)

    This event indicates that the raw input could not be matched
    to a single card - either no match was found, multiple candidates
    exist, or the input format is invalid.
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
        item_index: int,
        raw_text: str,
        reason: ResolutionReason,
        candidates: list[CandidateCard] | None = None,
    ) -> "CatalogUnresolvedEvent":
        """Factory method to create a CatalogUnresolvedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.catalog.unresolved.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="catalog-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "batch_id": str(batch_id),
                "item_index": item_index,
                "raw_text": raw_text,
                "reason": reason.value,
                "candidates": [c.model_dump() for c in candidates] if candidates else [],
                "unresolved_at": occurred_at.isoformat(),
            },
        )


class CatalogFailedEvent(BusinessEventEnvelope):
    """Event emitted when catalog resolution fails due to an error.

    Event type: evt.catalog.failed.v1

    Emitted by: Catalog Service
    Consumed by: BFF (to notify user of error)

    This event indicates a system error during resolution,
    distinct from unresolved which is a business outcome.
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
        item_index: int | None,
        error_code: str,
        error_message: str,
    ) -> "CatalogFailedEvent":
        """Factory method to create a CatalogFailedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.catalog.failed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="catalog-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "batch_id": str(batch_id),
                "item_index": item_index,
                "error_code": error_code,
                "error_message": error_message,
                "failed_at": occurred_at.isoformat(),
            },
        )
