"""Diagnostics support for eduVULCAN."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from . import EduVulcanConfigEntry
from .const import STORAGE_KEY_PREFIX, STORAGE_VERSION

TO_REDACT = {
    "private_key",
    "certificate",
    "fingerprint",
    "AccessToken",
    "Tokens",
    "Email",
    "Alias",
    "GivenName",
    "Surname",
    "FirstName",
    "GlobalKey",
    "storage_key",
    "Address",
    "EducatorsList",
    "CaretakerId",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: EduVulcanConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry with sensitive fields redacted."""
    storage_key = entry.data.get("storage_key") or f"{STORAGE_KEY_PREFIX}.{entry.entry_id}"
    store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, storage_key)
    stored_session = await store.async_load()

    coordinator = entry.runtime_data
    counts = {
        pid: {
            "grades": len(snap.grades),
            "schedule": len(snap.schedule),
            "schedule_changes": len(snap.schedule_changes),
            "homework": len(snap.homework),
            "exams": len(snap.exams),
            "attendance": len(snap.attendance),
            "messages": len(snap.messages),
            "lucky_number_supported": snap.lucky_number_supported,
        }
        for pid, snap in (coordinator.data or {}).items()
    }

    return {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "entry_options": dict(entry.options),
        "stored_session": async_redact_data(stored_session or {}, TO_REDACT),
        "snapshot_counts": counts,
    }
