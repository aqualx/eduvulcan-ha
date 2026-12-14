"""Constants for the eduVULCAN integration."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "eduvulcan"

CONF_AP_PAYLOAD = "ap_payload"
CONF_PUPIL_IDS = "pupil_ids"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_LOOKAHEAD_DAYS = "lookahead_days"
CONF_HOMEWORK_LOOKBACK_DAYS = "homework_lookback_days"
CONF_PER_SUBJECT_SENSORS = "per_subject_sensors"
CONF_FIRE_EVENTS = "fire_events"
CONF_TENANT_OVERRIDES = "tenant_overrides"

DEFAULT_SCAN_INTERVAL_MINUTES = 15
MIN_SCAN_INTERVAL_MINUTES = 5
DEFAULT_LOOKAHEAD_DAYS = 14
DEFAULT_HOMEWORK_LOOKBACK_DAYS = 7
DEFAULT_PER_SUBJECT_SENSORS = True
DEFAULT_FIRE_EVENTS = True

DEFAULT_SCAN_INTERVAL = timedelta(minutes=DEFAULT_SCAN_INTERVAL_MINUTES)

EVENT_EDUVULCAN = "eduvulcan_event"

STORAGE_VERSION = 1
STORAGE_KEY_PREFIX = "eduvulcan"
