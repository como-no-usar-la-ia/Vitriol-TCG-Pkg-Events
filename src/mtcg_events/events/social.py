"""Social domain events.

Eventos del dominio social — emisión a través del outbox de Social Service.
Consumidos por: notificaciones (futuro), feed de actividad (futuro).
"""

from datetime import datetime
from uuid import UUID

from ..envelope import BusinessEventEnvelope


class FriendshipRequestSentEvent(BusinessEventEnvelope):
    """Emitido cuando un usuario envía una solicitud de amistad.

    Event type: evt.social.friendship_request_sent.v1
    Producer: social-service
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        sender_id: UUID,
        target_id: UUID,
    ) -> "FriendshipRequestSentEvent":
        return cls(
            event_id=event_id,
            event_type="evt.social.friendship_request_sent.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="social-service",
            tenant_id=tenant_id,
            user_id=str(sender_id),
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "sender_id": str(sender_id),
                "target_id": str(target_id),
                "sent_at": occurred_at.isoformat(),
            },
        )


class FriendshipAcceptedEvent(BusinessEventEnvelope):
    """Emitido cuando una solicitud de amistad es aceptada.

    Event type: evt.social.friendship_accepted.v1
    Producer: social-service
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        user_id_1: UUID,
        user_id_2: UUID,
        accepted_by: UUID,
    ) -> "FriendshipAcceptedEvent":
        return cls(
            event_id=event_id,
            event_type="evt.social.friendship_accepted.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="social-service",
            tenant_id=tenant_id,
            user_id=str(accepted_by),
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "user_id_1": str(user_id_1),
                "user_id_2": str(user_id_2),
                "accepted_by": str(accepted_by),
                "accepted_at": occurred_at.isoformat(),
            },
        )


class FriendshipRemovedEvent(BusinessEventEnvelope):
    """Emitido cuando una amistad o solicitud es eliminada.

    Event type: evt.social.friendship_removed.v1
    Producer: social-service

    Cubre: rechazar solicitud, cancelar solicitud propia, remover amistad existente.
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        user_id_1: UUID,
        user_id_2: UUID,
        removed_by: UUID,
    ) -> "FriendshipRemovedEvent":
        return cls(
            event_id=event_id,
            event_type="evt.social.friendship_removed.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="social-service",
            tenant_id=tenant_id,
            user_id=str(removed_by),
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "user_id_1": str(user_id_1),
                "user_id_2": str(user_id_2),
                "removed_by": str(removed_by),
                "removed_at": occurred_at.isoformat(),
            },
        )


class UserBlockedEvent(BusinessEventEnvelope):
    """Emitido cuando un usuario bloquea a otro.

    Event type: evt.social.user_blocked.v1
    Producer: social-service
    """

    @classmethod
    def create(
        cls,
        *,
        event_id: UUID,
        occurred_at: datetime,
        tenant_id: str,
        correlation_id: str,
        idempotency_key: str,
        blocker_id: UUID,
        blocked_id: UUID,
    ) -> "UserBlockedEvent":
        return cls(
            event_id=event_id,
            event_type="evt.social.user_blocked.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="social-service",
            tenant_id=tenant_id,
            user_id=str(blocker_id),
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "blocker_id": str(blocker_id),
                "blocked_id": str(blocked_id),
                "blocked_at": occurred_at.isoformat(),
            },
        )
