"""Auth domain events.

Eventos del dominio de autenticación — emisión a través del outbox de Auth Service.
Consumidos por: Social Service (sync de UserProfileCache), notificaciones (futuro).
"""

from datetime import datetime
from uuid import UUID

from ..envelope import BusinessEventEnvelope


class UserUpdatedEvent(BusinessEventEnvelope):
    """Emitido al crear o actualizar el perfil de un usuario.

    Event type: evt.auth.user_updated.v1
    Producer: auth-service

    El consumer hace UPSERT por `user_id`, así que un solo evento cubre tanto
    el alta (`created=True`) como las modificaciones posteriores (`created=False`).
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
        user_id: UUID,
        full_name: str | None,
        avatar_id: str | None,
        created: bool,
    ) -> "UserUpdatedEvent":
        return cls(
            event_id=event_id,
            event_type="evt.auth.user_updated.v1",
            schema_version=1,
            occurred_at=occurred_at,
            producer="auth-service",
            tenant_id=tenant_id,
            user_id=str(user_id),
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            payload={
                "user_id": str(user_id),
                "full_name": full_name,
                "avatar_id": avatar_id,
                "created": created,
                "updated_at": occurred_at.isoformat(),
            },
        )
