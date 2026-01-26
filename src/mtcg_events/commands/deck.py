"""Deck domain commands."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from ..types import DeckFormat, TCGType


class DeckConstraints(BaseModel):
    """Constraints for deck generation."""

    model_config = ConfigDict(frozen=True)

    max_budget: float | None = None
    """Maximum total budget for the deck"""

    include_cards: list[str] | None = None
    """Card IDs that must be included"""

    exclude_cards: list[str] | None = None
    """Card IDs that must be excluded"""

    color_identity: list[str] | None = None
    """Color identity constraints (for MTG)"""

    use_owned_only: bool = False
    """Only use cards the user owns"""


class DeckGenerateCommand(BaseModel):
    """Command to generate a deck using AI suggestions.

    Event type: cmd.deck.generate.v1

    This command triggers the Deckbuilder service to generate
    a deck based on the provided parameters and constraints.
    """

    model_config = ConfigDict(frozen=True)

    request_id: UUID
    """Unique identifier for this generation request"""

    tcg: TCGType
    """Target trading card game"""

    format: DeckFormat
    """Target deck format"""

    strategy: str | None = None
    """Desired strategy or archetype (e.g., "aggro", "control", "combo")"""

    commander_id: str | None = None
    """Commander card ID (for Commander format)"""

    constraints: DeckConstraints | None = None
    """Additional constraints for deck generation"""

    @field_validator("strategy")
    @classmethod
    def validate_strategy(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            return None
        return v

    def to_payload(self) -> dict[str, Any]:
        """Convert to envelope payload dict."""
        return {
            "request_id": str(self.request_id),
            "tcg": self.tcg.value,
            "format": self.format.value,
            "strategy": self.strategy,
            "commander_id": self.commander_id,
            "constraints": self.constraints.model_dump() if self.constraints else None,
        }
