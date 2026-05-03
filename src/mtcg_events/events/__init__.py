"""Event schemas for MTCG."""

from .auth import UserUpdatedEvent
from .catalog import CatalogFailedEvent, CatalogResolvedEvent, CatalogUnresolvedEvent
from .deck import DeckFailedEvent, DeckGeneratedEvent
from .ingest import IngestAcceptedEvent, IngestFailedEvent
from .library import LibraryItemAddedEvent, LibraryItemRemovedEvent, LibraryItemUpdatedEvent
from .social import (
    FriendshipAcceptedEvent,
    FriendshipRemovedEvent,
    FriendshipRequestSentEvent,
    UserBlockedEvent,
)
from .vector import VectorFailedEvent, VectorIndexedEvent

__all__ = [
    # Auth events
    "UserUpdatedEvent",
    # Ingest events
    "IngestAcceptedEvent",
    "IngestFailedEvent",
    # Catalog events
    "CatalogResolvedEvent",
    "CatalogUnresolvedEvent",
    "CatalogFailedEvent",
    # Library events
    "LibraryItemAddedEvent",
    "LibraryItemUpdatedEvent",
    "LibraryItemRemovedEvent",
    # Vector events
    "VectorIndexedEvent",
    "VectorFailedEvent",
    # Deck events
    "DeckGeneratedEvent",
    "DeckFailedEvent",
    # Social events
    "FriendshipRequestSentEvent",
    "FriendshipAcceptedEvent",
    "FriendshipRemovedEvent",
    "UserBlockedEvent",
]
