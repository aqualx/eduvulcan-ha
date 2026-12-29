"""Focused coordinator tests using synthetic students and HA interface stubs."""

from __future__ import annotations

import importlib
import asyncio
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
from eduvulcan import EndpointNotSupportedError, VulcanApiError


@pytest.fixture
def integration(monkeypatch):
    """Load the integration without requiring a running Home Assistant instance."""
    root = Path(__file__).resolve().parents[1] / "custom_components" / "eduvulcan"

    def module(name, **values):
        result = ModuleType(name)
        result.__dict__.update(values)
        monkeypatch.setitem(sys.modules, name, result)
        return result

    class ConfigEntry:
        def __class_getitem__(cls, _item):
            return cls

    class Coordinator:
        def __class_getitem__(cls, _item):
            return cls

        def __init__(self, hass, _logger, *, config_entry, **_kwargs):
            self.hass = hass
            self.config_entry = config_entry
            self.data = {}

    class UpdateFailed(Exception):
        pass

    class ConfigEntryAuthFailed(Exception):
        pass

    class Platform:
        CALENDAR = "calendar"
        SENSOR = "sensor"
        TODO = "todo"

    ha = module("homeassistant")
    ha.__path__ = []
    helpers = module("homeassistant.helpers")
    helpers.__path__ = []
    ha.helpers = helpers
    components = module("homeassistant.components")
    components.__path__ = []
    ha.components = components
    util = module("homeassistant.util", slugify=lambda value: value.lower().replace(" ", "_"))
    util.__path__ = []
    util.dt = SimpleNamespace(now=lambda: datetime(2026, 12, 10, tzinfo=timezone.utc))
    module("homeassistant.config_entries", ConfigEntry=ConfigEntry)
    module("homeassistant.core", HomeAssistant=object)
    module("homeassistant.const", Platform=Platform)
    module("homeassistant.exceptions", ConfigEntryAuthFailed=ConfigEntryAuthFailed)
    module("homeassistant.helpers.update_coordinator", DataUpdateCoordinator=Coordinator, UpdateFailed=UpdateFailed)
    module("homeassistant.helpers.aiohttp_client", async_get_clientsession=lambda _hass: object())
    module("homeassistant.helpers.storage", Store=ConfigEntry)
    module("homeassistant.helpers.device_registry")
    module("homeassistant.helpers.entity_registry")
    module("homeassistant.components.frontend", add_extra_js_url=lambda *_args: None)
    module("homeassistant.components.http", StaticPathConfig=lambda *args, **kwargs: (args, kwargs))
    spec = importlib.util.spec_from_file_location(
        "_eduvulcan_test", root / "__init__.py", submodule_search_locations=[str(root)]
    )
    package = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, package)
    spec.loader.exec_module(package)
    coordinator = importlib.import_module("_eduvulcan_test.coordinator")
    identity = importlib.import_module("_eduvulcan_test.identity")
    yield package, coordinator, identity, UpdateFailed, util
    for name in list(sys.modules):
        if name.startswith("_eduvulcan_test."):
            sys.modules.pop(name)


@dataclass
class Session:
    students: list


def student(tenant):
    return SimpleNamespace(
        rest_url=f"https://{tenant}.example.invalid/api",
        pupil_id=42,
        pupil_base_url=f"https://{tenant}.example.invalid",
        constituent_id=1,
    )


def test_student_identity_preserves_case_sensitive_tenant_paths(integration):
    _package, _module, identity, _failure, _util = integration
    first = student("one")
    second = student("one")
    first.rest_url = "https://ONE.example.invalid/School"
    second.rest_url = "https://one.example.invalid/school"
    assert identity.student_key(first) != identity.student_key(second)
    second.rest_url = "https://one.example.invalid/School/"
    assert identity.student_key(first) == identity.student_key(second)


@pytest.mark.asyncio
async def test_duplicate_pupil_ids_use_the_correct_tenant(integration, monkeypatch):
    _package, module, identity, _failure, util = integration
    students = [student("one"), student("two")]
    calls = []

    class RootClient:
        async def ensure_valid_tokens(self):
            return Session(students)

        async def get_students(self, refresh=False):
            return students

    class StudentClient:
        def __init__(self, *, storage, **_kwargs):
            self.student = storage._session.students[0]

        async def get_grades(self, _pid):
            calls.append(self.student.rest_url)
            return [self.student.rest_url]

        async def get_schedule(self, _pid, start, end):
            assert start == util.dt.now().date()
            return []

        async def get_schedule_changes(self, *_args):
            return []

        get_homework = get_schedule_changes
        get_exams = get_schedule_changes
        get_attendance = get_schedule_changes
        get_messages = get_schedule_changes
        get_grades_summary = get_schedule_changes
        get_grades_average = get_schedule_changes

        async def get_lucky_number(self, *_args):
            return {"Number": 1}

    monkeypatch.setattr(module, "EduVulcanClient", StudentClient)
    monkeypatch.setattr(module, "merge_schedule_changes", lambda schedule, _changes: schedule)
    class HostDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 9)

    monkeypatch.setattr(module, "date", HostDate)
    hass = SimpleNamespace(config=SimpleNamespace(components=set()))
    entry = SimpleNamespace(entry_id="entry", data={"pupil_ids": [42]}, options={})
    coordinator = module.EduVulcanDataUpdateCoordinator(hass, entry, RootClient())
    coordinator._emit_bus_events = Mock()
    coordinator._import_historical_statistics = Mock()

    snapshots = await coordinator._async_update_data()

    assert set(snapshots) == {identity.student_key(item) for item in students}
    assert [snapshots[identity.student_key(item)].grades[0] for item in students] == calls
    assert len(set(calls)) == 2
    assert coordinator._emit_bus_events.call_count == 2

    entry.data["pupil_ids"] = [identity.student_key(students[1])]
    calls.clear()
    snapshots = await coordinator._async_update_data()
    assert list(snapshots) == [identity.student_key(students[1])]
    assert calls == [students[1].rest_url]


def test_events_track_students_separately_and_identify_the_source(integration):
    _package, module, identity, _failure, _util = integration
    students = [student("one"), student("two")]
    bus = SimpleNamespace(async_fire=Mock())
    coordinator = module.EduVulcanDataUpdateCoordinator(
        SimpleNamespace(bus=bus),
        SimpleNamespace(entry_id="entry", data={}, options={}),
        object(),
    )
    snapshots = [module.StudentSnapshot(student=item) for item in students]
    for snapshot in snapshots:
        coordinator._emit_bus_events(snapshot)
    snapshots[1].grades.append(SimpleNamespace(id=1, subject_name="Subject", content="5", comment=""))
    coordinator._emit_bus_events(snapshots[1])
    coordinator._emit_bus_events(snapshots[0])

    bus.async_fire.assert_called_once()
    payload = bus.async_fire.call_args.args[1]
    assert payload["pupil_id"] == 42
    assert payload["student_key"] == identity.student_key(students[1])
    assert payload["config_entry_id"] == "entry"


def test_external_statistics_are_scoped_by_entry_and_tenant(integration, monkeypatch):
    import re

    _package, module, identity, _failure, util = integration
    recorder = ModuleType("homeassistant.components.recorder")
    recorder.__path__ = []
    models = ModuleType("homeassistant.components.recorder.models")
    models.StatisticData = dict
    models.StatisticMetaData = dict
    models.StatisticMeanType = SimpleNamespace(ARITHMETIC="arithmetic")
    statistics = ModuleType("homeassistant.components.recorder.statistics")
    statistics.async_add_external_statistics = Mock()
    monkeypatch.setitem(sys.modules, recorder.__name__, recorder)
    monkeypatch.setitem(sys.modules, models.__name__, models)
    monkeypatch.setitem(sys.modules, statistics.__name__, statistics)
    util.dt.get_default_time_zone = lambda: timezone.utc
    hass = SimpleNamespace(config=SimpleNamespace(components={"recorder"}))
    entry_id = "01JEXAMPLE0000000000000000"
    coordinator = module.EduVulcanDataUpdateCoordinator(
        hass, SimpleNamespace(entry_id=entry_id, data={}, options={}), object()
    )
    pupils = [student("one"), student("two")]
    for pupil in pupils:
        pupil.first_name = "Synthetic"
        pupil.last_name = "Student"
        grade = SimpleNamespace(
            id=1, created_at="2026-12-01", modified_at="2026-12-01",
            normalized_value=5.0, value=5.0, weight=1, subject_name="Subject",
        )
        coordinator._import_historical_statistics(module.StudentSnapshot(student=pupil, grades=[grade]))

    metas = [call.args[1] for call in statistics.async_add_external_statistics.call_args_list]
    ids = {meta["statistic_id"] for meta in metas}
    for meta in metas:
        assert re.fullmatch(r"eduvulcan:[a-z0-9_]+", meta["statistic_id"])
        assert "unit_class" in meta
        assert meta["unit_class"] is None
    for pupil in pupils:
        prefix = f"eduvulcan:pupil_{entry_id.lower()}_{identity.student_key(pupil)}"
        assert f"{prefix}_subjects_average" in ids
        assert f"{prefix}_avg_subject" in ids
    assert len(ids) == 4


def test_external_statistics_import_failure_logs_warning(integration, monkeypatch, caplog):
    import logging

    _package, module, _identity, _failure, util = integration
    recorder = ModuleType("homeassistant.components.recorder")
    recorder.__path__ = []
    models = ModuleType("homeassistant.components.recorder.models")
    models.StatisticData = dict
    models.StatisticMetaData = dict
    models.StatisticMeanType = SimpleNamespace(ARITHMETIC="arithmetic")
    statistics = ModuleType("homeassistant.components.recorder.statistics")
    statistics.async_add_external_statistics = Mock(side_effect=ValueError("Invalid statistic_id"))
    monkeypatch.setitem(sys.modules, recorder.__name__, recorder)
    monkeypatch.setitem(sys.modules, models.__name__, models)
    monkeypatch.setitem(sys.modules, statistics.__name__, statistics)
    util.dt.get_default_time_zone = lambda: timezone.utc
    hass = SimpleNamespace(config=SimpleNamespace(components={"recorder"}))
    coordinator = module.EduVulcanDataUpdateCoordinator(
        hass, SimpleNamespace(entry_id="01JEXAMPLE0000000000000000", data={}, options={}), object()
    )
    pupil = student("one")
    pupil.first_name = "Synthetic"
    pupil.last_name = "Student"
    grade = SimpleNamespace(
        id=1, created_at="2026-12-01", modified_at="2026-12-01",
        normalized_value=5.0, value=5.0, weight=1, subject_name="Subject",
    )
    with caplog.at_level(logging.WARNING):
        coordinator._import_historical_statistics(module.StudentSnapshot(student=pupil, grades=[grade]))

    assert any("Failed to import overall grade statistics" in rec.message for rec in caplog.records)
    assert any("Failed to import Subject grade statistics" in rec.message for rec in caplog.records)


@pytest.mark.asyncio
async def test_diagnostics_omits_session_and_redacts_pupil_identifiers(integration, monkeypatch):
    import json

    _package, module, identity, _failure, _util = integration

    def fake_redact(data, to_redact):
        return {
            k: ("**REDACTED**" if k in to_redact else v)
            for k, v in data.items()
        }

    diag_comp = ModuleType("homeassistant.components.diagnostics")
    diag_comp.async_redact_data = fake_redact
    monkeypatch.setitem(sys.modules, diag_comp.__name__, diag_comp)
    diagnostics = importlib.import_module("_eduvulcan_test.diagnostics")

    pupils = [student("one"), student("two")]
    keys = [identity.student_key(p) for p in pupils]
    coordinator = SimpleNamespace(
        data={
            keys[0]: module.StudentSnapshot(student=pupils[0], grades=[object()]),
            keys[1]: module.StudentSnapshot(student=pupils[1], messages=[object(), object()]),
        }
    )
    entry = SimpleNamespace(
        entry_id="01JEXAMPLE0000000000000000",
        data={
            "storage_key": "eduvulcan_session.secret123",
            "pupil_ids": keys,
            "tenant_overrides": {},
        },
        options={"scan_interval": 15},
        runtime_data=coordinator,
    )

    result = await diagnostics.async_get_config_entry_diagnostics(object(), entry)

    assert "stored_session" not in result
    assert result["entry_data"]["storage_key"] == "**REDACTED**"
    assert result["entry_data"]["pupil_ids"] == "**REDACTED**"
    assert list(result["snapshot_counts"].keys()) == ["student_1", "student_2"]
    assert result["snapshot_counts"]["student_1"]["grades"] == 1
    assert result["snapshot_counts"]["student_2"]["messages"] == 2
    serialized = json.dumps(result)
    for key in keys:
        assert key not in serialized
    assert "42" not in serialized


@pytest.mark.asyncio
@pytest.mark.parametrize("endpoint", ["lucky", "summary", "average"])
async def test_optional_transient_errors_fail_refresh_without_emitting_events(integration, monkeypatch, endpoint):
    _package, module, _identity, failure, _util = integration
    students = [student("one")]

    class RootClient:
        async def ensure_valid_tokens(self):
            return Session(students)

        async def get_students(self, refresh=False):
            return students

    class StudentClient:
        def __init__(self, **_kwargs):
            pass

        async def empty(self, *_args):
            return []

        get_grades = empty
        get_schedule = empty
        get_schedule_changes = empty
        get_homework = empty
        get_exams = empty
        get_attendance = empty
        get_messages = empty

        async def get_lucky_number(self, *_args):
            if endpoint == "lucky":
                raise TimeoutError("synthetic timeout")
            return None

        async def get_grades_summary(self, *_args):
            if endpoint == "summary":
                raise VulcanApiError(500, "synthetic error")
            raise EndpointNotSupportedError("summary")

        async def get_grades_average(self, *_args):
            if endpoint == "average":
                raise TimeoutError("synthetic timeout")
            return []

    monkeypatch.setattr(module, "EduVulcanClient", StudentClient)
    monkeypatch.setattr(module, "merge_schedule_changes", lambda schedule, _changes: schedule)
    coordinator = module.EduVulcanDataUpdateCoordinator(
        SimpleNamespace(config=SimpleNamespace(components=set())),
        SimpleNamespace(entry_id="entry", data={}, options={}),
        RootClient(),
    )
    coordinator._emit_bus_events = Mock()
    with pytest.raises(failure):
        await coordinator._async_update_data()
    coordinator._emit_bus_events.assert_not_called()


@pytest.mark.asyncio
async def test_frontend_registration_is_serialized_and_failures_are_reported(integration, monkeypatch):
    package, _module, _identity, _failure, _util = integration
    urls = []
    registrations = []

    async def executor(_callable):
        await asyncio.sleep(0)
        return SimpleNamespace(st_mtime=123)

    async def register(paths):
        registrations.append(paths)
        await asyncio.sleep(0)

    hass = SimpleNamespace(
        data={},
        async_add_executor_job=executor,
        http=SimpleNamespace(async_register_static_paths=register),
    )
    monkeypatch.setattr(package, "add_extra_js_url", lambda _hass, url: urls.append(url))
    await asyncio.gather(package._async_register_frontend(hass), package._async_register_frontend(hass))
    assert len(registrations) == 1
    assert urls == ["/eduvulcan_static/eduvulcan-card.js?v=123"]

    async def broken_executor(_callable):
        raise OSError("synthetic filesystem failure")

    hass.data.clear()
    hass.async_add_executor_job = broken_executor
    with pytest.raises(OSError, match="synthetic filesystem failure"):
        await package._async_register_frontend(hass)
    assert not hass.data["eduvulcan"].get("frontend_registered")


def test_registry_migration_preserves_existing_entity_and_device(integration, monkeypatch):
    package, module, identity, _failure, _util = integration
    pupil = student("one")
    key = identity.student_key(pupil)
    entry = SimpleNamespace(entry_id="entry")
    coordinator = SimpleNamespace(data={key: module.StudentSnapshot(student=pupil)})
    entity = SimpleNamespace(unique_id="42_latest_grade", entity_id="sensor.example")
    device = SimpleNamespace(id="device", identifiers={("eduvulcan", "42")}, config_entry_id="entry")
    entity_registry = SimpleNamespace(async_update_entity=Mock())
    device_registry = SimpleNamespace(async_update_device=Mock())
    monkeypatch.setattr(package.er, "async_get", lambda _hass: entity_registry, raising=False)
    monkeypatch.setattr(package.er, "async_entries_for_config_entry", lambda *_args: [entity], raising=False)
    monkeypatch.setattr(package.dr, "async_get", lambda _hass: device_registry, raising=False)
    monkeypatch.setattr(package.dr, "async_entries_for_config_entry", lambda *_args: [device], raising=False)

    package._migrate_registry_ids(object(), entry, coordinator)

    entity_registry.async_update_entity.assert_called_once_with(
        "sensor.example", new_unique_id=f"entry_{key}_latest_grade"
    )
    device_registry.async_update_device.assert_called_once_with(
        "device", new_identifiers={("eduvulcan", f"entry_{key}")}
    )


def test_registry_migration_does_not_rewrite_a_shared_legacy_device(integration, monkeypatch):
    package, module, identity, _failure, _util = integration
    pupil = student("one")
    key = identity.student_key(pupil)
    device = SimpleNamespace(
        id="device", identifiers={("eduvulcan", "42")}, config_entries={"entry", "other"}
    )
    registry = SimpleNamespace(async_update_device=Mock())
    monkeypatch.setattr(package.er, "async_get", lambda _hass: object(), raising=False)
    monkeypatch.setattr(package.er, "async_entries_for_config_entry", lambda *_args: [], raising=False)
    monkeypatch.setattr(package.dr, "async_get", lambda _hass: registry, raising=False)
    monkeypatch.setattr(package.dr, "async_entries_for_config_entry", lambda *_args: [device], raising=False)

    package._migrate_registry_ids(
        object(),
        SimpleNamespace(entry_id="entry"),
        SimpleNamespace(data={key: module.StudentSnapshot(student=pupil)}),
    )

    registry.async_update_device.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_merges_additional_classes_and_all_day_events(integration, monkeypatch):
    from eduvulcan import ScheduleExtra, Vacation

    _package, module, identity, _failure, util = integration
    students = [student("one")]

    class RootClient:
        async def ensure_valid_tokens(self):
            return Session(students)

        async def get_students(self, refresh=False):
            return students

    class StudentClient:
        def __init__(self, **_kwargs):
            pass

        async def empty(self, *_args):
            return []

        get_grades = empty
        get_schedule = empty
        get_schedule_changes = empty
        get_homework = empty
        get_exams = empty
        get_attendance = empty
        get_messages = empty
        get_grades_summary = empty
        get_grades_average = empty
        get_trips = empty
        get_user_events = empty

        async def get_lucky_number(self, *_args):
            return None

        async def get_schedule_extra(self, *_args):
            return [
                ScheduleExtra.from_hebe(
                    {
                        "Id": 901,
                        "ScheduleExtraId": 901,
                        "DateAt": "2026-12-10",
                        "ExtraDescription": "Kółko robotyki",
                        "ScheduleDescription": "Zajęcia dodatkowe",
                        "SchedulePupilDescription": "Kółko robotyki",
                        "Teacher": {"DisplayName": "Teacher Extra"},
                        "TimeSlot": {"Start": "15:00", "End": "15:45", "Display": "15:00-15:45", "Position": 9},
                        "Room": {"Code": "202"},
                    }
                )
            ]

        async def get_vacations(self, *_args):
            return [
                Vacation.from_hebe(
                    {
                        "Id": 902,
                        "Name": "Dzień wolny",
                        "From": "2026-12-11",
                        "To": "2026-12-11",
                    }
                )
            ]

    monkeypatch.setattr(module, "EduVulcanClient", StudentClient)
    hass = SimpleNamespace(config=SimpleNamespace(components=set()))
    entry = SimpleNamespace(entry_id="entry", data={}, options={})
    coordinator = module.EduVulcanDataUpdateCoordinator(hass, entry, RootClient())
    coordinator._emit_bus_events = Mock()
    coordinator._import_historical_statistics = Mock()

    snapshots = await coordinator._async_update_data()
    snap = snapshots[identity.student_key(students[0])]
    assert len(snap.schedule) == 2
    assert snap.schedule[0].subject_name == "Kółko robotyki"
    assert snap.schedule[0].is_extra is True
    assert snap.schedule[1].subject_name == "Dzień wolny"
    assert snap.schedule[1].is_all_day is True
    assert snap.schedule[1].event_kind == "vacation"


@pytest.mark.asyncio
async def test_calendar_and_next_lesson_handle_all_day_and_extra_classes(integration, monkeypatch):
    from eduvulcan import Lesson

    _package, module, identity, _failure, util = integration
    util.dt.get_default_time_zone = lambda: timezone.utc
    util.dt.now = lambda: datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc)

    calendar_mod = ModuleType("homeassistant.components.calendar")

    @dataclass
    class CalendarEvent:
        start: date | datetime
        end: date | datetime
        summary: str
        location: str | None = None
        description: str | None = None

    class CalendarEntity:
        pass

    calendar_mod.CalendarEntity = CalendarEntity
    calendar_mod.CalendarEvent = CalendarEvent
    monkeypatch.setitem(sys.modules, "homeassistant.components.calendar", calendar_mod)

    sensor_mod = ModuleType("homeassistant.components.sensor")

    @dataclass(frozen=True, kw_only=True)
    class SensorEntityDescription:
        key: str = ""
        icon: str | None = None
        state_class: str | None = None
        suggested_display_precision: int | None = None
        entity_category: str | None = None

    sensor_mod.SensorEntity = object
    sensor_mod.SensorEntityDescription = SensorEntityDescription
    sensor_mod.SensorStateClass = SimpleNamespace(MEASUREMENT="measurement")
    monkeypatch.setitem(sys.modules, "homeassistant.components.sensor", sensor_mod)
    sys.modules["homeassistant.const"].EntityCategory = SimpleNamespace(DIAGNOSTIC="diagnostic")
    monkeypatch.setitem(
        sys.modules,
        "homeassistant.helpers.entity_platform",
        ModuleType("homeassistant.helpers.entity_platform"),
    )
    sys.modules["homeassistant.helpers.entity_platform"].AddEntitiesCallback = object
    monkeypatch.setitem(
        sys.modules,
        "homeassistant.helpers.update_coordinator",
        SimpleNamespace(
            DataUpdateCoordinator=sys.modules["homeassistant.helpers.update_coordinator"].DataUpdateCoordinator,
            UpdateFailed=sys.modules["homeassistant.helpers.update_coordinator"].UpdateFailed,
            CoordinatorEntity=type("CoordinatorEntity", (), {
                "__class_getitem__": classmethod(lambda cls, _item: cls),
                "__init__": lambda self, coordinator: setattr(self, "coordinator", coordinator),
            }),
        ),
    )
    sys.modules["homeassistant.helpers.device_registry"].DeviceInfo = dict
    sys.modules["homeassistant.helpers.device_registry"].DeviceEntryType = SimpleNamespace(SERVICE="service")

    cal_impl = importlib.import_module("_eduvulcan_test.calendar")
    sensor_impl = importlib.import_module("_eduvulcan_test.sensor")

    pupil = student("one")
    pupil.first_name = "Test"
    pupil.last_name = "Pupil"
    pupil.constituent_short = "SP1"
    pupil.unit_name = "School"
    pupil.class_name = "4a"
    pupil.portal_url = None
    pupil.api_version = "1.0"
    pupil.pupil_number = None
    key = identity.student_key(pupil)
    snap = module.StudentSnapshot(
        student=pupil,
        schedule=[
            Lesson(
                id=1,
                date_at="2026-12-22",
                start_time="",
                end_time="",
                time_slot_display="",
                position=0,
                subject_name="Zimowa przerwa",
                room_code="",
                teacher_name="",
                class_name="",
                is_substitution=False,
                change=None,
                is_all_day=True,
                event_kind="vacation",
            ),
            Lesson(
                id=2,
                date_at="2026-12-22",
                start_time="14:40",
                end_time="15:25",
                time_slot_display="14:40-15:25",
                position=8,
                subject_name="Kółko szachowe",
                room_code="105",
                teacher_name="Teacher Extra",
                class_name="",
                is_substitution=False,
                change=None,
                is_extra=True,
                event_kind="extra",
            ),
        ],
    )

    coordinator = SimpleNamespace(
        hass=SimpleNamespace(config=SimpleNamespace(language="en")),
        config_entry=SimpleNamespace(entry_id="entry"),
        data={key: snap},
    )
    cal = cal_impl.EduVulcanTimetableCalendar(coordinator, key)
    events = await cal.async_get_events(
        coordinator.hass,
        datetime(2026, 12, 22, 0, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 23, 23, 59, tzinfo=timezone.utc),
    )
    assert len(events) == 2
    assert events[0].start == date(2026, 12, 22)
    assert events[0].end == date(2026, 12, 23)
    assert events[0].summary == "Zimowa przerwa"
    assert events[1].summary == "[Additional] Kółko szachowe"
    assert events[1].location == "105"

    assert sensor_impl._next_lesson_value(snap) == "Kółko szachowe (14:40)"
    attrs = sensor_impl._next_lesson_attrs(snap)
    assert len(attrs["lessons"]) == 2
    assert attrs["lessons"][0]["is_all_day"] is True
    assert attrs["lessons"][0]["event_kind"] == "vacation"
    assert attrs["lessons"][1]["is_extra"] is True
