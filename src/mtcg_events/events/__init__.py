"""Event schemas for MTCG."""

from .catalog import CatalogFailedEvent, CatalogResolvedEvent, CatalogUnresolvedEvent
from .deck import DeckFailedEvent, DeckGeneratedEvent
from .ingest import IngestAcceptedEvent, IngestFailedEvent
from .library import LibraryItemAddedEvent, LibraryItemRemovedEvent, LibraryItemUpdatedEvent
from .vector import VectorFailedEvent, VectorIndexedEvent

__all__ = [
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
]
