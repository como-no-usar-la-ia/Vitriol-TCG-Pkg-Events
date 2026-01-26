"""Tests for command schemas."""

from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from mtcg_events import (
    IngestSubmitCommand,
    IngestItemPayload,
    LibraryUpsertItemCommand,
    DeckGenerateCommand,
    DeckConstraints,
    IngestionSource,
    CardCondition,
    TCGType,
    DeckFormat,
)


class TestIngestSubmitCommand:
    """Tests for IngestSubmitCommand."""

    def test_valid_command(self):
        """Test creating a valid ingest submit command."""
        cmd = IngestSubmitCommand(
            batch_id=uuid4(),
            source=IngestionSource.SCAN,
            items=[
                IngestItemPayload(raw_text="Lightning Bolt", quantity=4),
                IngestItemPayload(raw_text="Mountain", quantity=20),
            ],
        )
        assert len(cmd.items) == 2
        assert cmd.source == IngestionSource.SCAN

    def test_empty_items_rejected(self):
        """Test that empty items list is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            IngestSubmitCommand(
                batch_id=uuid4(),
                source=IngestionSource.CSV,
                items=[],
            )
        assert "items must not be empty" in str(exc_info.value)

    def test_item_empty_raw_text_rejected(self):
        """Test that item with empty raw_text is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            IngestItemPayload(raw_text="", quantity=1)
        assert "raw_text must not be empty" in str(exc_info.value)

    def test_item_zero_quantity_rejected(self):
        """Test that item with zero quantity is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            IngestItemPayload(raw_text="Lightning Bolt", quantity=0)
        assert "quantity must be positive" in str(exc_info.value)

    def test_to_payload(self):
        """Test conversion to payload dict."""
        batch_id = uuid4()
        cmd = IngestSubmitCommand(
            batch_id=batch_id,
            source=IngestionSource.PASTE,
            tcg="mtg",
            items=[
                IngestItemPayload(raw_text="Black Lotus", quantity=1),
            ],
        )
        payload = cmd.to_payload()
        assert payload["batch_id"] == str(batch_id)
        assert payload["source"] == "paste"
        assert payload["tcg"] == "mtg"
        assert len(payload["items"]) == 1
        assert payload["items"][0]["raw_text"] == "Black Lotus"


class TestLibraryUpsertItemCommand:
    """Tests for LibraryUpsertItemCommand."""

    def test_valid_command(self):
        """Test creating a valid library upsert command."""
        cmd = LibraryUpsertItemCommand(
            card_id=uuid4(),
            catalog_card_id="scryfall-123",
            quantity=4,
            condition=CardCondition.NEAR_MINT,
            is_foil=True,
            language="en",
        )
        assert cmd.quantity == 4
        assert cmd.is_foil is True

    def test_negative_quantity_rejected(self):
        """Test that negative quantity is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            LibraryUpsertItemCommand(
                card_id=uuid4(),
                catalog_card_id="scryfall-123",
                quantity=-1,
            )
        assert "quantity must be non-negative" in str(exc_info.value)

    def test_zero_quantity_allowed(self):
        """Test that zero quantity is allowed (for removal)."""
        cmd = LibraryUpsertItemCommand(
            card_id=uuid4(),
            catalog_card_id="scryfall-123",
            quantity=0,
        )
        assert cmd.quantity == 0

    def test_with_purchase_price(self):
        """Test command with purchase price."""
        cmd = LibraryUpsertItemCommand(
            card_id=uuid4(),
            catalog_card_id="scryfall-123",
            quantity=1,
            purchase_price=Decimal("99.99"),
        )
        payload = cmd.to_payload()
        assert payload["purchase_price"] == "99.99"

    def test_all_conditions(self):
        """Test all card conditions are valid."""
        for condition in CardCondition:
            cmd = LibraryUpsertItemCommand(
                card_id=uuid4(),
                catalog_card_id="test-123",
                quantity=1,
                condition=condition,
            )
            assert cmd.condition == condition


class TestDeckGenerateCommand:
    """Tests for DeckGenerateCommand."""

    def test_valid_command(self):
        """Test creating a valid deck generate command."""
        cmd = DeckGenerateCommand(
            request_id=uuid4(),
            tcg=TCGType.MTG,
            format=DeckFormat.COMMANDER,
            strategy="aggro",
            commander_id="scryfall-commander-123",
        )
        assert cmd.tcg == TCGType.MTG
        assert cmd.format == DeckFormat.COMMANDER

    def test_with_constraints(self):
        """Test command with constraints."""
        cmd = DeckGenerateCommand(
            request_id=uuid4(),
            tcg=TCGType.MTG,
            format=DeckFormat.MODERN,
            constraints=DeckConstraints(
                max_budget=500.0,
                use_owned_only=True,
                color_identity=["R", "G"],
            ),
        )
        assert cmd.constraints.max_budget == 500.0
        assert cmd.constraints.use_owned_only is True
        assert cmd.constraints.color_identity == ["R", "G"]

    def test_empty_strategy_becomes_none(self):
        """Test that empty strategy becomes None."""
        cmd = DeckGenerateCommand(
            request_id=uuid4(),
            tcg=TCGType.POKEMON,
            format=DeckFormat.POKEMON_STANDARD,
            strategy="   ",
        )
        assert cmd.strategy is None

    def test_to_payload(self):
        """Test conversion to payload dict."""
        request_id = uuid4()
        cmd = DeckGenerateCommand(
            request_id=request_id,
            tcg=TCGType.YUGIOH,
            format=DeckFormat.YUGIOH_ADVANCED,
        )
        payload = cmd.to_payload()
        assert payload["request_id"] == str(request_id)
        assert payload["tcg"] == "yugioh"
        assert payload["format"] == "yugioh_advanced"
