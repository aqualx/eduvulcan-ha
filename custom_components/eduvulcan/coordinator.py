"""DataUpdateCoordinator for eduVULCAN."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
import logging
from typing import Any

import aiohttp
from eduvulcan import (
    AttendanceRecord,
    EduVulcanClient,
    EndpointNotSupportedError,
    Exam,
    Grade,
    Homework,
    Lesson,
    MemoryStorage,
    Message,
    ReauthRequiredError,
    Student,
    VulcanApiError,
    merge_full_schedule,
    merge_schedule_changes,
)

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util, slugify

from .const import (
    CONF_FIRE_EVENTS,
    CONF_HOMEWORK_LOOKBACK_DAYS,
    CONF_LOOKAHEAD_DAYS,
    CONF_PUPIL_IDS,
    CONF_SCAN_INTERVAL,
    DEFAULT_FIRE_EVENTS,
    DEFAULT_HOMEWORK_LOOKBACK_DAYS,
    DEFAULT_LOOKAHEAD_DAYS,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
    EVENT_EDUVULCAN,
)
from .identity import student_key

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class StudentSnapshot:
    """All polled data for a single student."""

    student: Student
    grades: list[Grade] = field(default_factory=list)
    schedule: list[Lesson] = field(default_factory=list)
    schedule_changes: list[dict[str, Any]] = field(default_factory=list)
    homework: list[Homework] = field(default_factory=list)
    exams: list[Exam] = field(default_factory=list)
    attendance: list[AttendanceRecord] = field(default_factory=list)
    messages: list[Message] = field(default_factory=list)
    grades_summary: list[dict[str, Any]] = field(default_factory=list)
    grades_average: list[dict[str, Any]] = field(default_factory=list)
    lucky_number: dict[str, Any] | None = None
    lucky_number_supported: bool = True


class EduVulcanDataUpdateCoordinator(DataUpdateCoordinator[dict[str, StudentSnapshot]]):
    """Coordinator fetching eduVULCAN data for configured students."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: EduVulcanClient,
    ) -> None:
        scan_minutes = config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MINUTES
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=scan_minutes),
        )
        self.client = client
        self._unsupported_lucky: set[str] = set()
        self._previous_grade_ids: dict[str, set[int]] = {}
        self._previous_message_ids: dict[str, set[str]] = {}
        self._previous_change_count: dict[str, int] = {}
        self._previous_exam_ids: dict[str, set[int]] = {}
        self._previous_homework_ids: dict[str, set[int]] = {}
        self._previous_absence_ids: dict[str, set[int]] = {}
        self._imported_stats_signature: dict[str, tuple[int, str]] = {}

    @property
    def lookahead_days(self) -> int:
        return int(self.config_entry.options.get(CONF_LOOKAHEAD_DAYS, DEFAULT_LOOKAHEAD_DAYS))

    @property
    def homework_lookback_days(self) -> int:
        return int(
            self.config_entry.options.get(
                CONF_HOMEWORK_LOOKBACK_DAYS, DEFAULT_HOMEWORK_LOOKBACK_DAYS
            )
        )

    @property
    def fire_events(self) -> bool:
        return bool(self.config_entry.options.get(CONF_FIRE_EVENTS, DEFAULT_FIRE_EVENTS))

    async def _async_update_data(self) -> dict[str, StudentSnapshot]:
        try:
            session = await self.client.ensure_valid_tokens()
            all_students = await self.client.get_students(refresh=False)
        except ReauthRequiredError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with eduVULCAN: {err}") from err

        configured_ids: list[int | str] | None = self.config_entry.data.get(CONF_PUPIL_IDS)
        students = (
            [s for s in all_students if s.pupil_id in configured_ids or student_key(s) in configured_ids]
            if configured_ids
            else all_students
        )

        today = dt_util.now().date()
        end_date = today + timedelta(days=self.lookahead_days)
        att_from = today - timedelta(days=30)

        snapshots: dict[str, StudentSnapshot] = {}
        lucky_cache: dict[tuple[str, int], tuple[dict[str, Any] | None, bool]] = {}

        for student in students:
            pid = student.pupil_id
            key = student_key(student)
            if key in snapshots:
                raise UpdateFailed("Multiple students have the same tenant and pupil ID")
            student_client = EduVulcanClient(
                storage=MemoryStorage(replace(session, students=[student])),
                http_session=async_get_clientsession(self.hass),
                auto_refresh=False,
            )
            try:
                grades = await student_client.get_grades(pid)
                schedule = await student_client.get_schedule(pid, today, end_date)
                changes = await student_client.get_schedule_changes(pid, today, end_date)
                homework = await student_client.get_homework(
                    pid, today - timedelta(days=self.homework_lookback_days), end_date
                )
                exams = await student_client.get_exams(pid, today, end_date)
                attendance = await student_client.get_attendance(pid, att_from, today)
                messages = await student_client.get_messages(pid)
            except ReauthRequiredError as err:
                raise ConfigEntryAuthFailed(str(err)) from err
            except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
                raise UpdateFailed(f"Error fetching eduVULCAN data for {pid}: {err}") from err

            async def _fetch_optional(method_name: str, *args: Any) -> list[Any]:
                method = getattr(student_client, method_name, None)
                if method is None:
                    return []
                try:
                    return list(await method(*args) or [])
                except EndpointNotSupportedError:
                    return []
                except ReauthRequiredError as err:
                    raise ConfigEntryAuthFailed(str(err)) from err
                except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
                    raise UpdateFailed(
                        f"Error fetching eduVULCAN {method_name} for {pid}: {err}"
                    ) from err

            extra_schedule = await _fetch_optional("get_schedule_extra", pid, today, end_date)
            vacations = await _fetch_optional("get_vacations", pid, today, end_date)
            trips = await _fetch_optional("get_trips", pid, today, end_date)
            user_events = await _fetch_optional("get_user_events", pid)

            cache_key = (student.pupil_base_url, student.constituent_id)
            if cache_key in lucky_cache:
                lucky, lucky_supported = lucky_cache[cache_key]
                if not lucky_supported:
                    self._unsupported_lucky.add(key)
            else:
                lucky = None
                lucky_supported = key not in self._unsupported_lucky
                if lucky_supported:
                    try:
                        lucky = await student_client.get_lucky_number(pid, today)
                    except EndpointNotSupportedError:
                        self._unsupported_lucky.add(key)
                        lucky_supported = False
                    except ReauthRequiredError as err:
                        raise ConfigEntryAuthFailed(str(err)) from err
                    except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
                        raise UpdateFailed(f"Error fetching eduVULCAN lucky number for {pid}: {err}") from err
                lucky_cache[cache_key] = (lucky, lucky_supported)

            grades_summary: list[dict[str, Any]] = []
            grades_average: list[dict[str, Any]] = []
            try:
                grades_summary = await student_client.get_grades_summary(pid)
            except EndpointNotSupportedError:
                grades_summary = []
            except ReauthRequiredError as err:
                raise ConfigEntryAuthFailed(str(err)) from err
            except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
                raise UpdateFailed(f"Error fetching eduVULCAN grade summary for {pid}: {err}") from err
            try:
                grades_average = await student_client.get_grades_average(pid)
            except EndpointNotSupportedError:
                grades_average = []
            except ReauthRequiredError as err:
                raise ConfigEntryAuthFailed(str(err)) from err
            except (VulcanApiError, aiohttp.ClientError, TimeoutError) as err:
                raise UpdateFailed(f"Error fetching eduVULCAN grade averages for {pid}: {err}") from err

            merged_schedule = merge_schedule_changes(schedule, changes)
            if extra_schedule or vacations or trips or user_events:
                merged_schedule = merge_full_schedule(
                    merged_schedule,
                    [],
                    extra_schedule=extra_schedule,
                    vacations=vacations,
                    trips=trips,
                    user_events=user_events,
                    date_from=today,
                    date_to=end_date,
                )

            snapshots[key] = StudentSnapshot(
                student=student,
                grades=grades,
                schedule=merged_schedule,
                schedule_changes=changes,
                homework=homework,
                exams=exams,
                attendance=attendance,
                messages=messages,
                grades_summary=grades_summary,
                grades_average=grades_average,
                lucky_number=lucky,
                lucky_number_supported=lucky_supported,
            )

        for snapshot in snapshots.values():
            self._emit_bus_events(snapshot)
            self._import_historical_statistics(snapshot)

        return snapshots

    def _emit_bus_events(self, snapshot: StudentSnapshot) -> None:
        pid = snapshot.student.pupil_id
        key = student_key(snapshot.student)
        current_grade_ids = {g.id for g in snapshot.grades}
        current_msg_ids = {m.id for m in snapshot.messages}
        current_changes = len(snapshot.schedule_changes)
        current_exam_ids = {e.id for e in snapshot.exams}
        current_hw_ids = {h.id for h in snapshot.homework}
        current_absence_ids = {a.id for a in snapshot.attendance if a.is_absent and not a.is_justified}

        prev_grades = self._previous_grade_ids.get(key)
        prev_msgs = self._previous_message_ids.get(key)
        prev_changes = self._previous_change_count.get(key)
        prev_exams = self._previous_exam_ids.get(key)
        prev_hw = self._previous_homework_ids.get(key)
        prev_absences = self._previous_absence_ids.get(key)

        self._previous_grade_ids[key] = current_grade_ids
        self._previous_message_ids[key] = current_msg_ids
        self._previous_change_count[key] = current_changes
        self._previous_exam_ids[key] = current_exam_ids
        self._previous_homework_ids[key] = current_hw_ids
        self._previous_absence_ids[key] = current_absence_ids

        if not self.fire_events or prev_grades is None:
            return

        for grade in snapshot.grades:
            if grade.id not in prev_grades:
                self.hass.bus.async_fire(
                    EVENT_EDUVULCAN,
                    {
                        "type": "grade_added",
                        "pupil_id": pid,
                        "student_key": key,
                        "config_entry_id": self.config_entry.entry_id,
                        "subject": grade.subject_name,
                        "content": grade.content,
                        "comment": grade.comment,
                    },
                )

        if prev_msgs is not None:
            for msg in snapshot.messages:
                if msg.id not in prev_msgs:
                    self.hass.bus.async_fire(
                        EVENT_EDUVULCAN,
                        {
                            "type": "message_received",
                            "pupil_id": pid,
                            "student_key": key,
                            "config_entry_id": self.config_entry.entry_id,
                            "subject": msg.subject,
                            "sender": msg.sender_name,
                        },
                    )

        if prev_changes is not None and current_changes > prev_changes:
            self.hass.bus.async_fire(
                EVENT_EDUVULCAN,
                {
                    "type": "schedule_changed",
                    "pupil_id": pid,
                    "student_key": key,
                    "config_entry_id": self.config_entry.entry_id,
                    "changes_count": current_changes,
                },
            )

        if prev_exams is not None:
            for exam in snapshot.exams:
                if exam.id not in prev_exams:
                    self.hass.bus.async_fire(
                        EVENT_EDUVULCAN,
                        {
                            "type": "exam_added",
                            "pupil_id": pid,
                            "student_key": key,
                            "config_entry_id": self.config_entry.entry_id,
                            "subject": exam.subject_name,
                            "exam_type": exam.exam_type,
                            "deadline_at": exam.deadline_at,
                        },
                    )

        if prev_hw is not None:
            for hw in snapshot.homework:
                if hw.id not in prev_hw:
                    self.hass.bus.async_fire(
                        EVENT_EDUVULCAN,
                        {
                            "type": "homework_added",
                            "pupil_id": pid,
                            "student_key": key,
                            "config_entry_id": self.config_entry.entry_id,
                            "subject": hw.subject_name,
                            "deadline_at": hw.deadline_at,
                        },
                    )

        if prev_absences is not None:
            for att in snapshot.attendance:
                if att.id in current_absence_ids and att.id not in prev_absences:
                    self.hass.bus.async_fire(
                        EVENT_EDUVULCAN,
                        {
                            "type": "absence_recorded",
                            "pupil_id": pid,
                            "student_key": key,
                            "config_entry_id": self.config_entry.entry_id,
                            "date": att.day_at[:10],
                            "subject": att.subject_name,
                            "lesson_number": att.lesson_number,
                        },
                    )

    @staticmethod
    def _grade_numeric(g: Grade) -> float | None:
        if getattr(g, "normalized_value", None) is not None:
            return float(g.normalized_value)
        return float(g.value) if g.value is not None and 1.0 <= g.value <= 6.0 else None

    @classmethod
    def _weighted_avg(cls, grades: list[Grade]) -> float | None:
        vals = [(cls._grade_numeric(g), g.weight) for g in grades if cls._grade_numeric(g) is not None]
        if not vals:
            return None
        w_sum = sum(v * w for v, w in vals if w > 0)
        w_tot = sum(w for _, w in vals if w > 0)
        if w_tot > 0:
            return round(w_sum / w_tot, 2)
        return round(sum(v for v, _ in vals) / len(vals), 2)

    def _import_historical_statistics(self, snapshot: StudentSnapshot) -> None:
        """Backfill cumulative subject averages into HA long-term external statistics."""
        if "recorder" not in self.hass.config.components or not snapshot.grades:
            return

        pid = snapshot.student.pupil_id
        key = student_key(snapshot.student)
        latest_ts = max(
            (g.modified_at or g.created_at or "" for g in snapshot.grades),
            default="",
        )
        sig = (len(snapshot.grades), latest_ts)
        if self._imported_stats_signature.get(key) == sig:
            return

        try:
            from homeassistant.components.recorder.models import (
                StatisticData,
                StatisticMetaData,
            )
            from homeassistant.components.recorder.statistics import (
                async_add_external_statistics,
            )
        except ImportError:
            return

        try:
            from homeassistant.components.recorder.models import StatisticMeanType
        except ImportError:
            StatisticMeanType = None  # type: ignore[assignment]

        by_day: dict[str, list[Grade]] = defaultdict(list)
        for g in sorted(snapshot.grades, key=lambda gr: (gr.created_at, gr.id)):
            if g.created_at and len(g.created_at) >= 10 and self._grade_numeric(g) is not None:
                by_day[g.created_at[:10]].append(g)

        if not by_day:
            return

        local_tz = dt_util.get_default_time_zone()
        running_by_subj: dict[str, list[Grade]] = defaultdict(list)
        overall_stats: list[StatisticData] = []
        per_subj_stats: dict[str, list[StatisticData]] = defaultdict(list)

        for day_str in sorted(by_day):
            try:
                d = date.fromisoformat(day_str)
            except ValueError:
                continue
            start_dt = datetime(d.year, d.month, d.day, 12, 0, 0, tzinfo=local_tz).astimezone(timezone.utc)
            touched_subjects: set[str] = set()
            for g in by_day[day_str]:
                subj = g.subject_name or "Other"
                running_by_subj[subj].append(g)
                touched_subjects.add(subj)

            subj_avgs = [
                avg
                for items in running_by_subj.values()
                if (avg := self._weighted_avg(items)) is not None
            ]
            if subj_avgs:
                overall = round(sum(subj_avgs) / len(subj_avgs), 2)
                overall_stats.append(
                    StatisticData(start=start_dt, mean=overall, min=overall, max=overall)
                )

            for subj in touched_subjects:
                s_avg = self._weighted_avg(running_by_subj[subj])
                if s_avg is not None:
                    per_subj_stats[subj].append(
                        StatisticData(start=start_dt, mean=s_avg, min=s_avg, max=s_avg)
                    )

        student_name = f"{snapshot.student.first_name} {snapshot.student.last_name}".strip()
        stats_key = f"{self.config_entry.entry_id.lower()}_{key}"

        def _make_meta(stat_id: str, name: str) -> StatisticMetaData:
            kwargs: dict[str, Any] = {
                "has_sum": False,
                "name": name,
                "source": DOMAIN,
                "statistic_id": stat_id,
                "unit_class": None,
                "unit_of_measurement": None,
            }
            if StatisticMeanType is not None:
                kwargs["mean_type"] = StatisticMeanType.ARITHMETIC
            else:
                kwargs["has_mean"] = True
            return StatisticMetaData(**kwargs)

        if overall_stats:
            try:
                async_add_external_statistics(
                    self.hass,
                    _make_meta(
                        f"{DOMAIN}:pupil_{stats_key}_subjects_average",
                        f"{student_name} Subjects Average",
                    ),
                    overall_stats,
                )
            except Exception as err:
                _LOGGER.warning("Failed to import overall grade statistics for %s: %s", pid, err)

        for subj, stats in per_subj_stats.items():
            if not stats:
                continue
            slug = slugify(subj) or "other"
            try:
                async_add_external_statistics(
                    self.hass,
                    _make_meta(
                        f"{DOMAIN}:pupil_{stats_key}_avg_{slug}",
                        f"{student_name} Average {subj}",
                    ),
                    stats,
                )
            except Exception as err:
                _LOGGER.warning("Failed to import %s grade statistics for %s: %s", subj, pid, err)

        self._imported_stats_signature[key] = sig
