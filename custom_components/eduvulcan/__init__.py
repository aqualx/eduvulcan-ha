"""The eduVULCAN integration."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any

from eduvulcan import CallbackStorage, EduVulcanClient

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import Store

from .const import (
    CONF_TENANT_OVERRIDES,
    DOMAIN,
    STORAGE_KEY_PREFIX,
    STORAGE_VERSION,
)
from .coordinator import EduVulcanDataUpdateCoordinator
from .identity import student_key

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.CALENDAR,
    Platform.SENSOR,
    Platform.TODO,
]

type EduVulcanConfigEntry = ConfigEntry[EduVulcanDataUpdateCoordinator]


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Serve and register the custom Lovelace card JS once per HA instance."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    lock = domain_data.setdefault("frontend_lock", asyncio.Lock())
    async with lock:
        if domain_data.get("frontend_registered"):
            return

        frontend_dir = Path(__file__).parent / "frontend"
        card_path = frontend_dir / "eduvulcan-card.js"
        try:
            card_stat = await hass.async_add_executor_job(card_path.stat)
        except OSError:
            _LOGGER.exception("Unable to read the eduVULCAN frontend card")
            raise
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    "/eduvulcan_static",
                    str(frontend_dir),
                    cache_headers=False,
                )
            ]
        )
        version_tag = int(card_stat.st_mtime)
        add_extra_js_url(hass, f"/eduvulcan_static/eduvulcan-card.js?v={version_tag}")
        domain_data["frontend_registered"] = True


def _migrate_registry_ids(
    hass: HomeAssistant, entry: EduVulcanConfigEntry, coordinator: EduVulcanDataUpdateCoordinator
) -> None:
    """Preserve existing entity and device registry entries when scoping IDs."""
    students_by_id: dict[int, str] = {}
    for snapshot in coordinator.data.values():
        students_by_id.setdefault(snapshot.student.pupil_id, student_key(snapshot.student))

    entity_registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        if entity.unique_id.startswith(f"{entry.entry_id}_"):
            continue
        prefix, separator, suffix = entity.unique_id.partition("_")
        if not separator or not prefix.isdigit() or int(prefix) not in students_by_id:
            continue
        new_id = f"{entry.entry_id}_{students_by_id[int(prefix)]}_{suffix}"
        entity_registry.async_update_entity(entity.entity_id, new_unique_id=new_id)

    device_registry = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(device_registry, entry.entry_id):
        for domain, identifier in device.identifiers:
            if domain != DOMAIN or not identifier.isdigit() or int(identifier) not in students_by_id:
                continue
            if not hasattr(device, "config_entry_id") and len(device.config_entries) > 1:
                _LOGGER.warning("Cannot migrate a shared legacy eduVULCAN device automatically")
                continue
            new_id = f"{entry.entry_id}_{students_by_id[int(identifier)]}"
            identifiers = (device.identifiers - {(domain, identifier)}) | {(DOMAIN, new_id)}
            device_registry.async_update_device(device.id, new_identifiers=identifiers)
            break


async def async_setup_entry(hass: HomeAssistant, entry: EduVulcanConfigEntry) -> bool:
    """Set up eduVULCAN from a config entry."""
    await _async_register_frontend(hass)
    storage_key = entry.data.get("storage_key") or f"{STORAGE_KEY_PREFIX}.{entry.entry_id}"
    store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, storage_key)

    async def _load() -> dict[str, Any] | None:
        return await store.async_load()

    async def _save(data: dict[str, Any] | None) -> None:
        if data is None:
            await store.async_remove()
        else:
            await store.async_save(data)

    storage = CallbackStorage(loader=_load, saver=_save)
    overrides = entry.data.get(CONF_TENANT_OVERRIDES) or None

    client = EduVulcanClient(
        storage=storage,
        http_session=async_get_clientsession(hass),
        tenant_overrides=overrides,
    )

    coordinator = EduVulcanDataUpdateCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    _migrate_registry_ids(hass, entry, coordinator)

    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: EduVulcanConfigEntry) -> bool:
    """Unload an eduVULCAN config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: EduVulcanConfigEntry) -> None:
    """Remove persisted session storage when entry is deleted."""
    storage_key = entry.data.get("storage_key") or f"{STORAGE_KEY_PREFIX}.{entry.entry_id}"
    store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, storage_key)
    await store.async_remove()


async def _async_update_listener(hass: HomeAssistant, entry: EduVulcanConfigEntry) -> None:
    """Reload entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
