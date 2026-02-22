"""Tests for event schemas."""

from datetime import datetime, UTC
from uuid import uuid4

import pytest
from pydantic import ValidationError

from mtcg_events import (
    # Ingest events
    IngestAcceptedEvent,
    IngestFailedEvent,
    # Catalog events
    CatalogResolvedEvent,
    CatalogUnresolvedEvent,
    CatalogFailedEvent,
    ResolvedCardInfo,
    CandidateCard,
    # Library events
    LibraryItemAddedEvent,
    LibraryItemUpdatedEvent,
    LibraryItemRemovedEvent,
    # Vector events
    VectorIndexedEvent,
    VectorFailedEvent,
    # Deck events
    DeckGeneratedEvent,
    DeckFailedEvent,
    DeckCard,
    # Types
    IngestionSource,
    ResolutionReason,
    CardCondition,
    RemovalReason,
    TCGType,
    DeckFormat,
)


class TestIngestEvents:
    """Tests for ingest domain events."""

    def test_ingest_accepted_event(self):
        """Test creating IngestAcceptedEvent."""
        event = IngestAcceptedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            source=IngestionSource.SCAN,
            item_count=5,
        )
        assert event.event_type == "evt.ingest.accepted.v1"
        assert event.producer == "ingest-service"
        assert event.payload["item_count"] == 5

    def test_ingest_failed_event(self):
        """Test creating IngestFailedEvent."""
        event = IngestFailedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            source=IngestionSource.CSV,
            error_code="INVALID_FORMAT",
            error_message="CSV file has invalid headers",
        )
        assert event.event_type == "evt.ingest.failed.v1"
        assert event.payload["error_code"] == "INVALID_FORMAT"


class TestCatalogEvents:
    """Tests for catalog domain events."""

    def test_catalog_resolved_event(self):
        """Test creating CatalogResolvedEvent."""
        card_info = ResolvedCardInfo(
            catalog_item_id="550e8400-e29b-41d4-a716-446655440000",
            catalog_card_id="scryfall-abc123",
            name="Lightning Bolt",
            set_code="A25",
            set_name="Masters 25",
            collector_number="141",
            tcg="mtg",
            rarity="uncommon",
            image_uri="https://example.com/image.jpg",
        )
        event = CatalogResolvedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            item_index=0,
            raw_text="Lightning Bolt",
            quantity=4,
            card_info=card_info,
        )
        assert event.event_type == "evt.catalog.resolved.v1"
        assert event.payload["card"]["name"] == "Lightning Bolt"
        assert event.payload["quantity"] == 4

    def test_catalog_unresolved_event_ambiguous(self):
        """Test creating CatalogUnresolvedEvent with candidates."""
        candidates = [
            CandidateCard(
                catalog_card_id="id1",
                name="Bolt",
                set_code="M10",
                confidence=0.8,
            ),
            CandidateCard(
                catalog_card_id="id2",
                name="Lightning Bolt",
                set_code="A25",
                confidence=0.95,
            ),
        ]
        event = CatalogUnresolvedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            item_index=0,
            raw_text="bolt",
            reason=ResolutionReason.AMBIGUOUS,
            candidates=candidates,
        )
        assert event.event_type == "evt.catalog.unresolved.v1"
        assert event.payload["reason"] == "ambiguous"
        assert len(event.payload["candidates"]) == 2

    def test_candidate_confidence_validation(self):
        """Test that confidence must be between 0 and 1 (inclusive)."""
        from pydantic import ValidationError

        # Test valid values: boundaries and mid-range
        valid_card = CandidateCard(
            catalog_card_id="id1",
            name="Test",
            set_code="TST",
            confidence=0.5,
        )
        assert valid_card.confidence == 0.5

        # Test lower boundary (0.0 should be valid)
        valid_lower = CandidateCard(
            catalog_card_id="id2",
            name="Test",
            set_code="TST",
            confidence=0.0,
        )
        assert valid_lower.confidence == 0.0

        # Test upper boundary (1.0 should be valid)
        valid_upper = CandidateCard(
            catalog_card_id="id3",
            name="Test",
            set_code="TST",
            confidence=1.0,
        )
        assert valid_upper.confidence == 1.0

        # Test invalid values: > 1.0
        with pytest.raises(ValidationError):
            CandidateCard(
                catalog_card_id="id4",
                name="Test",
                set_code="TST",
                confidence=1.5,
            )

        # Test invalid values: < 0.0
        with pytest.raises(ValidationError):
            CandidateCard(
                catalog_card_id="id5",
                name="Test",
                set_code="TST",
                confidence=-0.1,
            )

    def test_catalog_failed_event(self):
        """Test creating CatalogFailedEvent."""
        event = CatalogFailedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            item_index=None,
            error_code="API_ERROR",
            error_message="External API unavailable",
        )
        assert event.event_type == "evt.catalog.failed.v1"
        assert event.payload["item_index"] is None


class TestLibraryEvents:
    """Tests for library domain events."""

    def test_library_item_added_event(self):
        """Test creating LibraryItemAddedEvent."""
        event = LibraryItemAddedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            item_id=uuid4(),
            catalog_card_id="scryfall-123",
            card_name="Black Lotus",
            quantity=1,
            condition=CardCondition.MINT,
            is_foil=False,
            language="en",
        )
        assert event.event_type == "evt.library.item_added.v1"
        assert event.payload["card_name"] == "Black Lotus"
        assert event.payload["condition"] == "mint"

    def test_library_item_updated_event(self):
        """Test creating LibraryItemUpdatedEvent."""
        event = LibraryItemUpdatedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            item_id=uuid4(),
            catalog_card_id="scryfall-123",
            card_name="Lightning Bolt",
            old_quantity=2,
            new_quantity=4,
            old_condition=CardCondition.NEAR_MINT,
            new_condition=CardCondition.PLAYED,
        )
        assert event.event_type == "evt.library.item_updated.v1"
        assert event.payload["old_quantity"] == 2
        assert event.payload["new_quantity"] == 4

    def test_library_item_removed_event(self):
        """Test creating LibraryItemRemovedEvent."""
        event = LibraryItemRemovedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            item_id=uuid4(),
            catalog_card_id="scryfall-123",
            card_name="Mountain",
            reason=RemovalReason.USER_ACTION,
            previous_quantity=10,
        )
        assert event.event_type == "evt.library.item_removed.v1"
        assert event.payload["reason"] == "user_action"


class TestVectorEvents:
    """Tests for vector indexer domain events."""

    def test_vector_indexed_event(self):
        """Test creating VectorIndexedEvent."""
        event = VectorIndexedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            catalog_card_id="scryfall-123",
            card_name="Lightning Bolt",
            embedding_model="text-embedding-3-small",
            embedding_dimensions=1536,
        )
        assert event.event_type == "evt.vector.indexed.v1"
        assert event.user_id is None  # Catalog-level
        assert event.payload["embedding_dimensions"] == 1536

    def test_vector_failed_event(self):
        """Test creating VectorFailedEvent."""
        event = VectorFailedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            catalog_card_id="scryfall-123",
            card_name="Test Card",
            error_code="EMBEDDING_ERROR",
            error_message="Model rate limit exceeded",
            retry_count=3,
        )
        assert event.event_type == "evt.vector.failed.v1"
        assert event.payload["retry_count"] == 3


class TestDeckEvents:
    """Tests for deck domain events."""

    def test_deck_generated_event(self):
        """Test creating DeckGeneratedEvent."""
        main_deck = [
            DeckCard(
                catalog_card_id="id1",
                card_name="Lightning Bolt",
                quantity=4,
                category="spell",
                is_owned=True,
            ),
            DeckCard(
                catalog_card_id="id2",
                card_name="Mountain",
                quantity=20,
                category="land",
                is_owned=True,
            ),
        ]
        event = DeckGeneratedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            request_id=uuid4(),
            deck_id=uuid4(),
            deck_name="Mono Red Burn",
            tcg=TCGType.MTG,
            format=DeckFormat.MODERN,
            main_deck=main_deck,
            strategy_notes="Fast aggro deck",
            estimated_price=150.0,
        )
        assert event.event_type == "evt.deck.generated.v1"
        assert event.payload["deck_name"] == "Mono Red Burn"
        assert event.payload["card_count"] == 24  # 4 + 20
        assert len(event.payload["main_deck"]) == 2

    def test_deck_card_quantity_validation(self):
        """Test that deck card quantity must be positive."""
        with pytest.raises(ValidationError):
            DeckCard(
                catalog_card_id="id1",
                card_name="Test",
                quantity=0,
            )

    def test_deck_failed_event(self):
        """Test creating DeckFailedEvent."""
        event = DeckFailedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            request_id=uuid4(),
            tcg=TCGType.POKEMON,
            format=DeckFormat.POKEMON_STANDARD,
            error_code="GENERATION_FAILED",
            error_message="Insufficient card pool",
        )
        assert event.event_type == "evt.deck.failed.v1"
        assert event.payload["error_code"] == "GENERATION_FAILED"


class TestEventSerialization:
    """Tests for event serialization/deserialization."""

    def test_roundtrip_serialization(self):
        """Test that events can be serialized and deserialized."""
        original = IngestAcceptedEvent.create(
            event_id=uuid4(),
            occurred_at=datetime.now(UTC),
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            batch_id=uuid4(),
            source=IngestionSource.SCAN,
            item_count=10,
        )
        json_str = original.model_dump_json()
        restored = IngestAcceptedEvent.model_validate_json(json_str)
        assert restored.event_id == original.event_id
        assert restored.payload == original.payload
