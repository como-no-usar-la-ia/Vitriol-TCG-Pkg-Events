"""Library domain commands."""

from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..types import CardCondition


class LibraryUpsertItemCommand(BaseModel):
    """Command to add or update a card in user's library.

    Event type: cmd.library.upsert_item.v1

    This command is typically triggered after catalog resolution,
    but can also be sent directly for manual library edits.
    """

    model_config = ConfigDict(frozen=True)

    card_id: UUID
    """Resolved card ID from catalog"""

    catalog_card_id: str
    """External card ID in the catalog (e.g., Scryfall ID)"""

    quantity: int
    """Number of copies to set (absolute, not delta)"""

    condition: CardCondition = CardCondition.NEAR_MINT
    """Physical condition of the card"""

    is_foil: bool = False
    """Whether the card is foil/holographic"""

    language: str = "en"
    """Language code (ISO 639-1)"""

    purchase_price: Decimal | None = None
    """Optional purchase price for tracking"""

    notes: str | None = None
    """User notes about this card"""

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v < 0:
            raise ValueError("quantity must be non-negative")
        return v

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if not v or len(v) < 2:
            raise ValueError("language must be a valid language code")
        return v.lower()

    def to_payload(self) -> dict[str, Any]:
        """Convert to envelope payload dict."""
        return {
            "card_id": str(self.card_id),
            "catalog_card_id": self.catalog_card_id,
            "quantity": self.quantity,
            "condition": self.condition.value,
            "is_foil": self.is_foil,
            "language": self.language,
            "purchase_price": str(self.purchase_price) if self.purchase_price else None,
            "notes": self.notes,
        }
