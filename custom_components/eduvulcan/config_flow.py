"""Config flow for eduVULCAN integration."""

from __future__ import annotations

import json
import logging
import uuid
from typing import Any

import aiohttp
from eduvulcan import (
    EduVulcanClient,
    EduVulcanError,
    MemoryStorage,
    ReauthRequiredError,
    SessionData,
    Student,
    VulcanApiError,
)
import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store

from .const import (
    CONF_AP_PAYLOAD,
    CONF_FIRE_EVENTS,
    CONF_HOMEWORK_LOOKBACK_DAYS,
    CONF_LOOKAHEAD_DAYS,
    CONF_PER_SUBJECT_SENSORS,
    CONF_PUPIL_IDS,
    CONF_SCAN_INTERVAL,
    CONF_TENANT_OVERRIDES,
    DEFAULT_FIRE_EVENTS,
    DEFAULT_HOMEWORK_LOOKBACK_DAYS,
    DEFAULT_LOOKAHEAD_DAYS,
    DEFAULT_PER_SUBJECT_SENSORS,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
    MIN_SCAN_INTERVAL_MINUTES,
    STORAGE_KEY_PREFIX,
    STORAGE_VERSION,
)
from .identity import student_key

_LOGGER = logging.getLogger(__name__)


async def _bootstrap_from_payload(
    hass_session: aiohttp.ClientSession,
    raw_payload: str,
    tenant_overrides: dict[str, str] | None,
) -> tuple[SessionData, list[Student]]:
    """Bootstrap from either /api/ap (HTML/JSON) or a pre-generated session.json."""
    stripped = raw_payload.strip()
    initial_session: SessionData | None = None

    if stripped.startswith("{"):
        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, dict) and "keypair" in parsed and "ap" in parsed:
                initial_session = SessionData.from_dict(parsed)
        except (ValueError, KeyError, TypeError):
            initial_session = None

    storage = MemoryStorage(initial_session)
    async with EduVulcanClient(
        storage=storage,
        http_session=hass_session,
        tenant_overrides=tenant_overrides,
    ) as client:
        if initial_session is not None:
            await client.ensure_valid_tokens()
            students = await client.get_students(refresh=True)
        else:
            students = await client.bootstrap(raw_payload)
        session_data = await storage.load()
        if session_data is None:
            raise ReauthRequiredError("Session was not created.")
        return session_data, students


class EduVulcanConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for eduVULCAN."""

    VERSION = 1

    def __init__(self) -> None:
        self._pending_session: SessionData | None = None
        self._pending_students: list[Student] = []
        self._pending_overrides: dict[str, str] | None = None

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EduVulcanOptionsFlow(config_entry)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            raw_payload = user_input[CONF_AP_PAYLOAD]
            overrides_raw = (user_input.get(CONF_TENANT_OVERRIDES) or "").strip()
            overrides: dict[str, str] | None = None

            if overrides_raw:
                try:
                    parsed_ov = json.loads(overrides_raw)
                    if not isinstance(parsed_ov, dict):
                        raise ValueError("Overrides must be a JSON object")
                    overrides = {str(k): str(v) for k, v in parsed_ov.items()}
                except ValueError:
                    errors["base"] = "invalid_payload"

            if not errors:
                try:
                    session_data, students = await _bootstrap_from_payload(
                        async_get_clientsession(self.hass),
                        raw_payload,
                        overrides,
                    )
                except (ValueError, json.JSONDecodeError):
                    errors["base"] = "invalid_payload"
                except (ReauthRequiredError, VulcanApiError) as err:
                    _LOGGER.warning("eduVULCAN auth/API error during setup: %s", err)
                    errors["base"] = "auth_failed"
                except (aiohttp.ClientError, TimeoutError):
                    errors["base"] = "cannot_connect"
                except EduVulcanError as err:
                    _LOGGER.warning("eduVULCAN error during setup: %s", err)
                    errors["base"] = "auth_failed"
                except Exception:
                    _LOGGER.exception("Unexpected error during eduVULCAN setup")
                    errors["base"] = "unknown"
                else:
                    if not students:
                        errors["base"] = "no_students"
                    else:
                        unique_key = ",".join(
                            sorted(f"{s.rest_url}:{s.pupil_id}" for s in students)
                        )
                        await self.async_set_unique_id(unique_key)
                        self._abort_if_unique_id_configured()

                        self._pending_session = session_data
                        self._pending_students = students
                        self._pending_overrides = overrides

                        if len(students) == 1:
                            return await self._create_entry_with_pupils([student_key(students[0])])
                        return await self.async_step_students()

        schema = vol.Schema(
            {
                vol.Required(CONF_AP_PAYLOAD): selector.TextSelector(
                    selector.TextSelectorConfig(multiline=True)
                ),
                vol.Optional(CONF_TENANT_OVERRIDES, default=""): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "login_url": "https://eduvulcan.pl",
                "api_url": "https://eduvulcan.pl/api/ap",
            },
        )

    async def async_step_students(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            pupil_ids = list(user_input[CONF_PUPIL_IDS])
            return await self._create_entry_with_pupils(pupil_ids)

        options = [
            selector.SelectOptionDict(
                value=student_key(s),
                label=f"{s.first_name} {s.last_name} ({s.class_name} - {s.unit_name})",
            )
            for s in self._pending_students
        ]
        default_ids = [student_key(s) for s in self._pending_students]
        schema = vol.Schema(
            {
                vol.Required(CONF_PUPIL_IDS, default=default_ids): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=options,
                        multiple=True,
                        mode=selector.SelectSelectorMode.LIST,
                    )
                )
            }
        )
        return self.async_show_form(step_id="students", data_schema=schema)

    async def _create_entry_with_pupils(self, pupil_ids: list[str]) -> ConfigFlowResult:
        assert self._pending_session is not None
        storage_key = f"{STORAGE_KEY_PREFIX}.{uuid.uuid4().hex}"
        store: Store[dict[str, Any]] = Store(self.hass, STORAGE_VERSION, storage_key)
        await store.async_save(self._pending_session.to_dict())

        selected = [s for s in self._pending_students if student_key(s) in pupil_ids]
        title = ", ".join(f"{s.first_name} {s.last_name}" for s in selected) or "eduVULCAN"

        return self.async_create_entry(
            title=title,
            data={
                "storage_key": storage_key,
                CONF_PUPIL_IDS: pupil_ids,
                CONF_TENANT_OVERRIDES: self._pending_overrides or {},
            },
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            raw_payload = user_input[CONF_AP_PAYLOAD]
            overrides = reauth_entry.data.get(CONF_TENANT_OVERRIDES) or None
            try:
                session_data, _ = await _bootstrap_from_payload(
                    async_get_clientsession(self.hass),
                    raw_payload,
                    overrides,
                )
            except (ValueError, json.JSONDecodeError):
                errors["base"] = "invalid_payload"
            except (ReauthRequiredError, VulcanApiError) as err:
                _LOGGER.warning("eduVULCAN auth/API error during reauth: %s", err)
                errors["base"] = "auth_failed"
            except (aiohttp.ClientError, TimeoutError):
                errors["base"] = "cannot_connect"
            except EduVulcanError as err:
                _LOGGER.warning("eduVULCAN error during reauth: %s", err)
                errors["base"] = "auth_failed"
            except Exception:
                _LOGGER.exception("Unexpected error during eduVULCAN reauth")
                errors["base"] = "unknown"
            else:
                storage_key = reauth_entry.data["storage_key"]
                store: Store[dict[str, Any]] = Store(
                    self.hass, STORAGE_VERSION, storage_key
                )
                await store.async_save(session_data.to_dict())
                return self.async_update_reload_and_abort(
                    reauth_entry, reason="reauth_successful"
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_AP_PAYLOAD): selector.TextSelector(
                    selector.TextSelectorConfig(multiline=True)
                )
            }
        )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "login_url": "https://eduvulcan.pl",
                "api_url": "https://eduvulcan.pl/api/ap",
            },
        )


class EduVulcanOptionsFlow(OptionsFlow):
    """Handle eduVULCAN options."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        opts = self._config_entry.options
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=opts.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MINUTES),
                ): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL_MINUTES, max=1440)),
                vol.Required(
                    CONF_LOOKAHEAD_DAYS,
                    default=opts.get(CONF_LOOKAHEAD_DAYS, DEFAULT_LOOKAHEAD_DAYS),
                ): vol.All(vol.Coerce(int), vol.Range(min=1, max=60)),
                vol.Required(
                    CONF_HOMEWORK_LOOKBACK_DAYS,
                    default=opts.get(
                        CONF_HOMEWORK_LOOKBACK_DAYS, DEFAULT_HOMEWORK_LOOKBACK_DAYS
                    ),
                ): vol.All(vol.Coerce(int), vol.Range(min=0, max=90)),
                vol.Required(
                    CONF_PER_SUBJECT_SENSORS,
                    default=opts.get(
                        CONF_PER_SUBJECT_SENSORS, DEFAULT_PER_SUBJECT_SENSORS
                    ),
                ): bool,
                vol.Required(
                    CONF_FIRE_EVENTS,
                    default=opts.get(CONF_FIRE_EVENTS, DEFAULT_FIRE_EVENTS),
                ): bool,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
