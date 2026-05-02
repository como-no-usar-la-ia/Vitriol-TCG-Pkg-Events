"""Tests para social domain events."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from mtcg_events import (
    FriendshipAcceptedEvent,
    FriendshipRemovedEvent,
    FriendshipRequestSentEvent,
    UserBlockedEvent,
)


def _common_kwargs():
    return {
        "event_id": uuid4(),
        "occurred_at": datetime.now(UTC),
        "tenant_id": "tenant-123",
        "correlation_id": "corr-789",
        "idempotency_key": "idem-001",
    }


class TestFriendshipRequestSentEvent:
    def test_create_request_sent(self):
        sender = uuid4()
        target = uuid4()
        event = FriendshipRequestSentEvent.create(
            **_common_kwargs(),
            sender_id=sender,
            target_id=target,
        )
        assert event.event_type == "evt.social.friendship_request_sent.v1"
        assert event.producer == "social-service"
        assert event.user_id == str(sender)
        assert event.payload["sender_id"] == str(sender)
        assert event.payload["target_id"] == str(target)
        assert "sent_at" in event.payload

    def test_event_is_immutable(self):
        event = FriendshipRequestSentEvent.create(
            **_common_kwargs(),
            sender_id=uuid4(),
            target_id=uuid4(),
        )
        with pytest.raises(ValidationError):
            event.tenant_id = "otro-tenant"


class TestFriendshipAcceptedEvent:
    def test_create_accepted(self):
        u1 = uuid4()
        u2 = uuid4()
        event = FriendshipAcceptedEvent.create(
            **_common_kwargs(),
            user_id_1=u1,
            user_id_2=u2,
            accepted_by=u2,
        )
        assert event.event_type == "evt.social.friendship_accepted.v1"
        assert event.producer == "social-service"
        assert event.user_id == str(u2)
        assert event.payload["user_id_1"] == str(u1)
        assert event.payload["user_id_2"] == str(u2)
        assert event.payload["accepted_by"] == str(u2)


class TestFriendshipRemovedEvent:
    def test_create_removed(self):
        u1 = uuid4()
        u2 = uuid4()
        event = FriendshipRemovedEvent.create(
            **_common_kwargs(),
            user_id_1=u1,
            user_id_2=u2,
            removed_by=u1,
        )
        assert event.event_type == "evt.social.friendship_removed.v1"
        assert event.producer == "social-service"
        assert event.user_id == str(u1)
        assert event.payload["removed_by"] == str(u1)


class TestUserBlockedEvent:
    def test_create_blocked(self):
        blocker = uuid4()
        blocked = uuid4()
        event = UserBlockedEvent.create(
            **_common_kwargs(),
            blocker_id=blocker,
            blocked_id=blocked,
        )
        assert event.event_type == "evt.social.user_blocked.v1"
        assert event.producer == "social-service"
        assert event.user_id == str(blocker)
        assert event.payload["blocker_id"] == str(blocker)
        assert event.payload["blocked_id"] == str(blocked)


class TestEventTypeValidation:
    """Verifica que el event_type cumple el patrón evt.[domain].[action].v[n]."""

    def test_all_social_events_match_pattern(self):
        events = [
            FriendshipRequestSentEvent.create(
                **_common_kwargs(), sender_id=uuid4(), target_id=uuid4(),
            ),
            FriendshipAcceptedEvent.create(
                **_common_kwargs(),
                user_id_1=uuid4(), user_id_2=uuid4(), accepted_by=uuid4(),
            ),
            FriendshipRemovedEvent.create(
                **_common_kwargs(),
                user_id_1=uuid4(), user_id_2=uuid4(), removed_by=uuid4(),
            ),
            UserBlockedEvent.create(
                **_common_kwargs(), blocker_id=uuid4(), blocked_id=uuid4(),
            ),
        ]
        for e in events:
            assert e.event_type.startswith("evt.social.")
            assert e.event_type.endswith(".v1")
            assert e.schema_version == 1
