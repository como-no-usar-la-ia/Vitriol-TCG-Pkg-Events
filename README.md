# ⚠️ Archivo educativo — no usar en producción

Este repositorio se publica **tal como quedó**, como parte de la colección
[«Cómo NO usar la IA»](https://github.com/como-no-usar-la-ia): un museo de
anti-patrones sobre lo que ocurre cuando un sistema grande queda en manos de
agentes de IA sin los controles adecuados.

- **No lo uses en producción.** Credenciales, hosts y datos personales fueron
  reemplazados por placeholders, así que lo más probable es que no funcione.
- **Sin soporte ni mantenimiento.** Las ramas y el historial se conservan a propósito.
- Licencia: [AGPL-3.0](LICENSE). Las marcas y los materiales de terceros
  pertenecen a sus dueños.

---

# mtcg-events

Event schemas for Multi-TCG Card Collection Management System.

This package provides Pydantic v2 models for all events and commands used in the MTCG microservices architecture.

## Installation

```bash
pip install -e .
```

For development:

```bash
pip install -e ".[dev]"
```

## Usage

```python
from mtcg_events import EventEnvelope, IngestAcceptedEvent
from mtcg_events.types import IngestionSource
from uuid import uuid4
from datetime import datetime, UTC

# Create an event
event = IngestAcceptedEvent(
    event_id=uuid4(),
    event_type="evt.ingest.accepted.v1",
    schema_version=1,
    occurred_at=datetime.now(UTC),
    producer="ingest-service",
    tenant_id="tenant-123",
    user_id="user-456",
    correlation_id="corr-789",
    idempotency_key="idem-001",
    payload={
        "batch_id": str(uuid4()),
        "source": "scan",
        "item_count": 5
    }
)

# Serialize to JSON
json_data = event.model_dump_json()
```

## Event Types

### Commands (cmd.*)
- `IngestSubmitCommand` - cmd.ingest.submit.v1
- `LibraryUpsertItemCommand` - cmd.library.upsert_item.v1
- `DeckGenerateCommand` - cmd.deck.generate.v1

### Events (evt.*)
- `IngestAcceptedEvent` - evt.ingest.accepted.v1
- `IngestFailedEvent` - evt.ingest.failed.v1
- `CatalogResolvedEvent` - evt.catalog.resolved.v1
- `CatalogUnresolvedEvent` - evt.catalog.unresolved.v1
- `CatalogFailedEvent` - evt.catalog.failed.v1
- `LibraryItemAddedEvent` - evt.library.item_added.v1
- `LibraryItemUpdatedEvent` - evt.library.item_updated.v1
- `LibraryItemRemovedEvent` - evt.library.item_removed.v1
- `VectorIndexedEvent` - evt.vector.indexed.v1
- `VectorFailedEvent` - evt.vector.failed.v1
- `DeckGeneratedEvent` - evt.deck.generated.v1
- `DeckFailedEvent` - evt.deck.failed.v1

## Testing

```bash
pytest tests/ -v
```
