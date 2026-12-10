from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

CANONICAL_FILE_CHANGED = "file_changed"

# Tabla cerrada de alias obsoletos hacia el nombre canonico del evento.
_DEPRECATED_EVENT_ALIASES = {"file_change": CANONICAL_FILE_CHANGED}


def normalize_event_name(name: str, *, warn: bool = True) -> str:
    """Devuelve el nombre canonico del evento; los alias obsoletos se registran en stderr."""
    canonical = _DEPRECATED_EVENT_ALIASES.get(name)
    if canonical is None:
        return name
    if warn:
        logger.warning(
            "El evento '%s' esta obsoleto; usar '%s'",
            name,
            canonical,
        )
    return canonical


def with_canonical_event(context: dict[str, Any]) -> dict[str, Any]:
    """Devuelve una copia del contexto con `event` canonico, sin mutar el original."""
    event = context.get("event")
    if not isinstance(event, str):
        return context
    return {**context, "event": normalize_event_name(event)}


def event_names_match(trigger_event: object, context_event: object) -> bool:
    """Compara nombres de evento tras normalizar alias, sin registrar advertencias."""
    if trigger_event == context_event:
        return True
    if not isinstance(trigger_event, str) or not isinstance(context_event, str):
        return False
    return normalize_event_name(trigger_event, warn=False) == normalize_event_name(
        context_event, warn=False
    )
