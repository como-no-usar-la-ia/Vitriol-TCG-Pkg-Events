"""Ingest domain commands."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..types import IngestionSource


class IngestItemPayload(BaseModel):
    """Payload for a single item in an ingest submission."""

    model_config = ConfigDict(frozen=True)

    raw_text: str
    """Raw text input (card name, scan OCR result, etc.)"""

    quantity: int = 1
    """Number of copies"""

    metadata: dict[str, Any] | None = None
    """Additional metadata from source (e.g., scan confidence, CSV row number)"""

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("quantity must be positive")
        return v

    @field_validator("raw_text")
    @classmethod
    def validate_raw_text(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("raw_text must not be empty")
        return v.strip()


class IngestSubmitPayload(BaseModel):
    """Payload for cmd.ingest.submit.v1."""

    model_config = ConfigDict(frozen=True)

    batch_id: UUID
    """Unique identifier for this ingestion batch"""

    source: IngestionSource
    """Source of the ingestion (scan, csv, import, paste)"""

    tcg: str | None = None
    """Optional TCG type hint (mtg, pokemon, yugioh)"""

    items: list[IngestItemPayload]
    """List of items to ingest"""

    @field_validator("items")
    @classmethod
    def validate_items_not_empty(cls, v: list[IngestItemPayload]) -> list[IngestItemPayload]:
        if not v:
            raise ValueError("items must not be empty")
        return v


class IngestSubmitCommand(BaseModel):
    """Command to submit cards for ingestion.

    Event type: cmd.ingest.submit.v1

    This command is sent by clients (BFF) to request ingestion of cards.
    The Ingest Service will validate and accept/reject the submission.
    """

    model_config = ConfigDict(frozen=True)

    batch_id: UUID
    source: IngestionSource
    tcg: str | None = None
    items: list[IngestItemPayload]

    @field_validator("items")
    @classmethod
    def validate_items_not_empty(cls, v: list[IngestItemPayload]) -> list[IngestItemPayload]:
        if not v:
            raise ValueError("items must not be empty")
        return v

    def to_payload(self) -> dict[str, Any]:
        """Convert to envelope payload dict."""
        return {
            "batch_id": str(self.batch_id),
            "source": self.source.value,
            "tcg": self.tcg,
            "items": [
                {
                    "raw_text": item.raw_text,
                    "quantity": item.quantity,
                    "metadata": item.metadata,
                }
                for item in self.items
            ],
        }
