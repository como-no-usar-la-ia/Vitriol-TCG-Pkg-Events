"""Tests para auth domain events."""

from datetime import UTC, datetime
from uuid import uuid4

from mtcg_events import UserUpdatedEvent


def _common_kwargs():
    return {
        "event_id": uuid4(),
        "occurred_at": datetime.now(UTC),
        "tenant_id": "tenant-123",
        "correlation_id": "corr-456",
        "idempotency_key": "idem-789",
    }


class TestUserUpdatedEvent:
    def test_create_user_updated_on_register(self):
        user_id = uuid4()
        event = UserUpdatedEvent.create(
            **_common_kwargs(),
            user_id=user_id,
            full_name="María Pérez",
            avatar_id=None,
            created=True,
        )
        assert event.event_type == "evt.auth.user_updated.v1"
        assert event.producer == "auth-service"
        assert event.schema_version == 1
        assert event.user_id == str(user_id)
        assert event.payload["user_id"] == str(user_id)
        assert event.payload["full_name"] == "María Pérez"
        assert event.payload["avatar_id"] is None
        assert event.payload["created"] is True

    def test_create_user_updated_on_profile_change(self):
        user_id = uuid4()
        event = UserUpdatedEvent.create(
            **_common_kwargs(),
            user_id=user_id,
            full_name="Nuevo Nombre",
            avatar_id="avatar-42",
            created=False,
        )
        assert event.payload["created"] is False
        assert event.payload["avatar_id"] == "avatar-42"

    def test_payload_includes_iso_updated_at(self):
        kwargs = _common_kwargs()
        event = UserUpdatedEvent.create(
            **kwargs,
            user_id=uuid4(),
            full_name=None,
            avatar_id=None,
            created=True,
        )
        assert event.payload["updated_at"] == kwargs["occurred_at"].isoformat()
