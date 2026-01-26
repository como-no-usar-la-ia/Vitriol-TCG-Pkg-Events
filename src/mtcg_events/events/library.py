"""Library domain events."""

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from ..envelope import BusinessEventEnvelope
from ..types import CardCondition, RemovalReason


class LibraryItemData(BaseModel):
    """Common data for library item events."""

    model_config = ConfigDict(frozen=True)

    item_id: UUID
    """Library item ID (user's copy)"""

    catalog_card_id: str
    """External card ID in the catalog"""

    card_name: str
    """Card name for convenience"""

    quantity: int
    """Number of copies"""

    condition: CardCondition
    """Physical condition"""

    is_foil: bool
    """Whether the card is foil"""

    language: str
    """Language code"""


class LibraryItemAddedEvent(BusinessEventEnvelope):
    """Event emitted when a new card is added to user's library.

    Event type: evt.library.item_added.v1

    Emitted by: Library Service
    Consumed by: Vector Indexer (for user collection stats), Search Service

    This event indicates a new card entry was created in the user's library.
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
        item_id: UUID,
        catalog_card_id: str,
        card_name: str,
        quantity: int,
        condition: CardCondition,
        is_foil: bool = False,
        language: str = "en",
        batch_id: UUID | None = None,
    ) -> "LibraryItemAddedEvent":
        """Factory method to create a LibraryItemAddedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.library.item_added.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="library-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "item_id": str(item_id),
                "catalog_card_id": catalog_card_id,
                "card_name": card_name,
                "quantity": quantity,
                "condition": condition.value,
                "is_foil": is_foil,
                "language": language,
                "batch_id": str(batch_id) if batch_id else None,
                "added_at": occurred_at.isoformat(),
            },
        )


class LibraryItemUpdatedEvent(BusinessEventEnvelope):
    """Event emitted when a library item is updated.

    Event type: evt.library.item_updated.v1

    Emitted by: Library Service
    Consumed by: Search Service (to update user collection info)

    This event indicates an existing library entry was modified
    (quantity, condition, etc.).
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
        item_id: UUID,
        catalog_card_id: str,
        card_name: str,
        old_quantity: int,
        new_quantity: int,
        old_condition: CardCondition | None = None,
        new_condition: CardCondition | None = None,
        changes: dict[str, Any] | None = None,
    ) -> "LibraryItemUpdatedEvent":
        """Factory method to create a LibraryItemUpdatedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.library.item_updated.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="library-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "item_id": str(item_id),
                "catalog_card_id": catalog_card_id,
                "card_name": card_name,
                "old_quantity": old_quantity,
                "new_quantity": new_quantity,
                "old_condition": old_condition.value if old_condition else None,
                "new_condition": new_condition.value if new_condition else None,
                "changes": changes or {},
                "updated_at": occurred_at.isoformat(),
            },
        )


class LibraryItemRemovedEvent(BusinessEventEnvelope):
    """Event emitted when a library item is removed.

    Event type: evt.library.item_removed.v1

    Emitted by: Library Service
    Consumed by: Search Service (to update user collection info)

    This event indicates a library entry was removed entirely
    (quantity set to 0 or explicit deletion).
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
        item_id: UUID,
        catalog_card_id: str,
        card_name: str,
        reason: RemovalReason,
        previous_quantity: int,
    ) -> "LibraryItemRemovedEvent":
        """Factory method to create a LibraryItemRemovedEvent."""
        return cls(
            event_id=event_id,
            event_type="evt.library.item_removed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="library-service",
            tenant_id=tenant_id,
            user_id=user_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "item_id": str(item_id),
                "catalog_card_id": catalog_card_id,
                "card_name": card_name,
                "reason": reason.value,
                "previous_quantity": previous_quantity,
                "removed_at": occurred_at.isoformat(),
            },
        )
