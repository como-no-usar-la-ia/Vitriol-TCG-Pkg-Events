"""Tests for EventEnvelope and related base classes."""

from datetime import datetime, UTC
from uuid import uuid4

import pytest
from pydantic import ValidationError

from mtcg_events import EventEnvelope, CommandEnvelope, BusinessEventEnvelope


class TestEventEnvelope:
    """Tests for EventEnvelope base class."""

    def test_valid_envelope(self):
        """Test creating a valid event envelope."""
        event = EventEnvelope(
            event_id=uuid4(),
            event_type="evt.ingest.accepted.v1",
            schema_version=1,
            occurred_at=datetime.now(UTC),
            producer="test-service",
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={"key": "value"},
        )
        assert event.event_type == "evt.ingest.accepted.v1"
        assert event.schema_version == 1
        assert event.tenant_id == "tenant-123"

    def test_envelope_is_immutable(self):
        """Test that envelope is frozen (immutable)."""
        event = EventEnvelope(
            event_id=uuid4(),
            event_type="evt.test.event.v1",
            schema_version=1,
            occurred_at=datetime.now(UTC),
            producer="test-service",
            tenant_id="tenant-123",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={},
        )
        with pytest.raises(ValidationError):
            event.tenant_id = "new-tenant"

    def test_invalid_event_type_format(self):
        """Test that invalid event_type format raises error."""
        with pytest.raises(ValidationError) as exc_info:
            EventEnvelope(
                event_id=uuid4(),
                event_type="invalid.format",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )
        assert "event_type must match pattern" in str(exc_info.value)

    def test_invalid_event_type_missing_version(self):
        """Test that event_type without version raises error."""
        with pytest.raises(ValidationError):
            EventEnvelope(
                event_id=uuid4(),
                event_type="evt.ingest.accepted",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )

    def test_empty_producer_rejected(self):
        """Test that empty producer is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            EventEnvelope(
                event_id=uuid4(),
                event_type="evt.test.event.v1",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )
        assert "must not be empty" in str(exc_info.value)

    def test_empty_tenant_id_rejected(self):
        """Test that empty tenant_id is rejected."""
        with pytest.raises(ValidationError):
            EventEnvelope(
                event_id=uuid4(),
                event_type="evt.test.event.v1",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="  ",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )

    def test_zero_schema_version_rejected(self):
        """Test that schema_version of 0 is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            EventEnvelope(
                event_id=uuid4(),
                event_type="evt.test.event.v1",
                schema_version=0,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )
        assert "schema_version must be positive" in str(exc_info.value)

    def test_user_id_optional(self):
        """Test that user_id can be None."""
        event = EventEnvelope(
            event_id=uuid4(),
            event_type="sys.health.check.v1",
            schema_version=1,
            occurred_at=datetime.now(UTC),
            producer="system",
            tenant_id="tenant-123",
            user_id=None,
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={},
        )
        assert event.user_id is None

    def test_serialization_to_json(self):
        """Test that envelope serializes to JSON correctly."""
        event_id = uuid4()
        occurred_at = datetime.now(UTC)
        event = EventEnvelope(
            event_id=event_id,
            event_type="evt.test.event.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="test-service",
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={"data": "test"},
        )
        json_str = event.model_dump_json()
        assert str(event_id) in json_str
        assert "tenant-123" in json_str
        assert '"data":"test"' in json_str or '"data": "test"' in json_str


class TestCommandEnvelope:
    """Tests for CommandEnvelope."""

    def test_valid_command(self):
        """Test creating a valid command envelope."""
        cmd = CommandEnvelope(
            event_id=uuid4(),
            event_type="cmd.ingest.submit.v1",
            schema_version=1,
            occurred_at=datetime.now(UTC),
            producer="bff-service",
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={},
        )
        assert cmd.event_type.startswith("cmd.")

    def test_non_command_event_type_rejected(self):
        """Test that non-command event_type is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            CommandEnvelope(
                event_id=uuid4(),
                event_type="evt.ingest.accepted.v1",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )
        assert "must start with 'cmd.'" in str(exc_info.value)


class TestBusinessEventEnvelope:
    """Tests for BusinessEventEnvelope."""

    def test_valid_business_event(self):
        """Test creating a valid business event envelope."""
        event = BusinessEventEnvelope(
            event_id=uuid4(),
            event_type="evt.catalog.resolved.v1",
            schema_version=1,
            occurred_at=datetime.now(UTC),
            producer="catalog-service",
            tenant_id="tenant-123",
            user_id="user-456",
            correlation_id="corr-789",
            idempotency_key="idem-001",
            payload={},
        )
        assert event.event_type.startswith("evt.")

    def test_non_event_type_rejected(self):
        """Test that non-event event_type is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            BusinessEventEnvelope(
                event_id=uuid4(),
                event_type="cmd.ingest.submit.v1",
                schema_version=1,
                occurred_at=datetime.now(UTC),
                producer="test-service",
                tenant_id="tenant-123",
                correlation_id="corr-789",
                idempotency_key="idem-001",
                payload={},
            )
        assert "must start with 'evt.'" in str(exc_info.value)
