"""Shared enums and types for MTCG events."""

from enum import Enum


class IngestionSource(str, Enum):
    """Source of card ingestion."""
    SCAN = "scan"
    CSV = "csv"
    IMPORT = "import"
    PASTE = "paste"
    API = "api"


class CardCondition(str, Enum):
    """Physical condition of a card."""
    MINT = "mint"
    NEAR_MINT = "near_mint"
    LIGHTLY_PLAYED = "lightly_played"
    PLAYED = "played"
    HEAVILY_PLAYED = "heavily_played"
    DAMAGED = "damaged"


class ResolutionReason(str, Enum):
    """Reason why a card could not be resolved."""
    AMBIGUOUS = "ambiguous"
    NOT_FOUND = "not_found"
    NOT_IN_CATALOG = "not_in_catalog"
    INVALID_FORMAT = "__REDACTADO_AUTHORIZATION__"


class RemovalReason(str, Enum):
    """Reason for removing a card from library."""
    USER_ACTION = "user_action"
    SYSTEM_CLEANUP = "system_cleanup"


class TCGType(str, Enum):
    """Supported Trading Card Games."""
    MTG = "mtg"  # Magic: The Gathering
    POKEMON = "pokemon"
    YUGIOH = "yugioh"
    LAIREN = "lairen"  # Lairen TCG (Argentine trading card game)


class DeckFormat(str, Enum):
    """Supported deck formats."""
    # MTG Formats
    STANDARD = "standard"
    MODERN = "modern"
    LEGACY = "legacy"
    VINTAGE = "vintage"
    COMMANDER = "commander"
    PAUPER = "pauper"
    PIONEER = "pioneer"
    # Pokemon Formats
    POKEMON_STANDARD = "pokemon_standard"
    POKEMON_EXPANDED = "pokemon_expanded"
    # Yu-Gi-Oh Formats
    YUGIOH_ADVANCED = "yugioh_advanced"
    YUGIOH_TRADITIONAL = "yugioh_traditional"
