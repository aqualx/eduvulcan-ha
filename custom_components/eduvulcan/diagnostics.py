"""Diagnostics support for eduVULCAN."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import EduVulcanConfigEntry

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
    "pupil_ids",
    "Address",
    "EducatorsList",
    "CaretakerId",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: EduVulcanConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry with sensitive fields redacted."""
    coordinator = entry.runtime_data
    counts = {
        f"student_{index}": {
            "grades": len(snap.grades),
            "schedule": len(snap.schedule),
            "schedule_changes": len(snap.schedule_changes),
            "homework": len(snap.homework),
            "exams": len(snap.exams),
            "attendance": len(snap.attendance),
            "messages": len(snap.messages),
            "lucky_number_supported": snap.lucky_number_supported,
        }
        for index, snap in enumerate((coordinator.data or {}).values(), start=1)
    }

    return {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "entry_options": dict(entry.options),
        "snapshot_counts": counts,
    }
