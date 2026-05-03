"""MTCG Events - Event schemas for Multi-TCG Card Collection Management System.

This package provides Pydantic v2 models for all events and commands
used in the MTCG microservices architecture.
"""

from .envelope import BusinessEventEnvelope, CommandEnvelope, EventEnvelope
from .types import (
    CardCondition,
    DeckFormat,
    IngestionSource,
    RemovalReason,
    ResolutionReason,
    TCGType,
)

# Commands
from .commands import (
    DeckGenerateCommand,
    IngestSubmitCommand,
    LibraryUpsertItemCommand,
)
from .commands.ingest import IngestItemPayload, IngestSubmitPayload
from .commands.deck import DeckConstraints

# Events
from .events import (
    # Auth
    UserUpdatedEvent,
    # Ingest
    IngestAcceptedEvent,
    IngestFailedEvent,
    # Catalog
    CatalogResolvedEvent,
    CatalogUnresolvedEvent,
    CatalogFailedEvent,
    # Library
    LibraryItemAddedEvent,
    LibraryItemUpdatedEvent,
    LibraryItemRemovedEvent,
    # Vector
    VectorIndexedEvent,
    VectorFailedEvent,
    # Deck
    DeckGeneratedEvent,
    DeckFailedEvent,
    # Social
    FriendshipRequestSentEvent,
    FriendshipAcceptedEvent,
    FriendshipRemovedEvent,
    UserBlockedEvent,
)
from .events.catalog import CandidateCard, ResolvedCardInfo
from .events.deck import DeckCard
from .events.library import LibraryItemData

__version__ = "0.1.0"

__all__ = [
    # Version
    "__version__",
    # Auth Events
    "UserUpdatedEvent",
    # Envelope
    "EventEnvelope",
    "CommandEnvelope",
    "BusinessEventEnvelope",
    # Types
    "IngestionSource",
    "CardCondition",
    "ResolutionReason",
    "RemovalReason",
    "TCGType",
    "DeckFormat",
    # Commands
    "IngestSubmitCommand",
    "IngestItemPayload",
    "IngestSubmitPayload",
    "LibraryUpsertItemCommand",
    "DeckGenerateCommand",
    "DeckConstraints",
    # Ingest Events
    "IngestAcceptedEvent",
    "IngestFailedEvent",
    # Catalog Events
    "CatalogResolvedEvent",
    "CatalogUnresolvedEvent",
    "CatalogFailedEvent",
    "ResolvedCardInfo",
    "CandidateCard",
    # Library Events
    "LibraryItemAddedEvent",
    "LibraryItemUpdatedEvent",
    "LibraryItemRemovedEvent",
    "LibraryItemData",
    # Vector Events
    "VectorIndexedEvent",
    "VectorFailedEvent",
    # Deck Events
    "DeckGeneratedEvent",
    "DeckFailedEvent",
    "DeckCard",
    # Social Events
    "FriendshipRequestSentEvent",
    "FriendshipAcceptedEvent",
    "FriendshipRemovedEvent",
    "UserBlockedEvent",
]
