"""Deck domain events."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..envelope import BusinessEventEnvelope
from ..types import DeckFormat, TCGType


class DeckCard(BaseModel):
    """A card in a generated deck."""

    model_config = ConfigDict(frozen=True)

    catalog_card_id: str
    """External card ID in the catalog"""

    card_name: str
    """Card name"""

    quantity: int
    """Number of copies in the deck"""

    category: str | None = None
    """Category in deck (e.g., 'creature', 'land', 'spell')"""

    is_owned: bool = False
    """Whether the user owns this card"""

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("quantity must be positive")
        return v


class DeckGeneratedEvent(BusinessEventEnvelope):
    """Event emitted when a deck is successfully generated.

    Event type: evt.deck.generated.v1

    Emitted by: Deckbuilder Service
    Consumed by: BFF (to present to user)

    This event contains the complete generated deck with
    card recommendations.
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
        request_id: UUID,
        deck_id: UUID,
        deck_name: str,
        tcg: TCGType,
        format: DeckFormat,
        main_deck: list[DeckCard],
        sideboard: list[DeckCard] | None = None,
        commander: DeckCard | None = None,
        strategy_notes: str | None = None,
        estimated_price: float | None = None,
    ) -> "DeckGeneratedEvent":
        """Factory method to create a DeckGeneratedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.deck.generated.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="deckbuilder-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "request_id": str(request_id),
                "deck_id": str(deck_id),
                "deck_name": deck_name,
                "tcg": tcg.value,
                "format": format.value,
                "main_deck": [c.model_dump() for c in main_deck],
                "sideboard": [c.model_dump() for c in sideboard] if sideboard else [],
                "commander": commander.model_dump() if commander else None,
                "strategy_notes": strategy_notes,
                "estimated_price": estimated_price,
                "card_count": sum(c.quantity for c in main_deck),
                "generated_at": occurred_at.isoformat(),
            },
        )


class DeckFailedEvent(BusinessEventEnvelope):
    """Event emitted when deck generation fails.

    Event type: evt.deck.failed.v1

    Emitted by: Deckbuilder Service
    Consumed by: BFF (to notify user)

    This event indicates that deck generation could not be completed.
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
        request_id: UUID,
        tcg: TCGType,
        format: DeckFormat,
        error_code: str,
        error_message: str,
    ) -> "DeckFailedEvent":
        """Factory method to create a DeckFailedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.deck.failed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="deckbuilder-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "request_id": str(request_id),
                "tcg": tcg.value,
                "format": format.value,
                "error_code": error_code,
                "error_message": error_message,
                "failed_at": occurred_at.isoformat(),
            },
        )
