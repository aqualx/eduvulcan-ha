"""Calendar platform for eduVULCAN (Timetable & Exams)."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import EduVulcanConfigEntry
from .coordinator import EduVulcanDataUpdateCoordinator
from .entity import EduVulcanEntity
from .i18n import get_lang, tr


def _combine_local(date_str: str, time_str: str) -> datetime | None:
    if not date_str or not time_str:
        return None
    try:
        naive = datetime.strptime(f"{date_str[:10]} {time_str[:5]}", "%Y-%m-%d %H:%M")
        return naive.replace(tzinfo=dt_util.get_default_time_zone())
    except ValueError:
        return None


def _parse_date(date_str: str) -> date | None:
    if not date_str:
        return None
    try:
        return date.fromisoformat(date_str[:10])
    except ValueError:
        return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EduVulcanConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up eduVULCAN calendars from config entry."""
    coordinator = entry.runtime_data
    entities: list[CalendarEntity] = []
    for pupil_id in coordinator.data:
        entities.append(EduVulcanTimetableCalendar(coordinator, pupil_id))
        entities.append(EduVulcanExamsCalendar(coordinator, pupil_id))
    async_add_entities(entities)


def _event_sort_key(ev: CalendarEvent) -> tuple[date, int, datetime]:
    if isinstance(ev.start, datetime):
        return (ev.start.date(), 1, ev.start)
    return (ev.start, 0, datetime.min.replace(tzinfo=dt_util.get_default_time_zone()))


class EduVulcanTimetableCalendar(EduVulcanEntity, CalendarEntity):
    """Calendar entity representing the student's timetable."""

    def __init__(self, coordinator: EduVulcanDataUpdateCoordinator, pupil_id: str) -> None:
        super().__init__(coordinator, pupil_id, "timetable")

    def _build_events(self) -> list[CalendarEvent]:
        snap = self.snapshot
        if snap is None:
            return []
        lang = get_lang(self.coordinator)
        events: list[CalendarEvent] = []
        for lesson in snap.schedule:
            is_all_day = bool(getattr(lesson, "is_all_day", False)) or (
                not lesson.start_time and not lesson.end_time
            )
            is_extra = bool(getattr(lesson, "is_extra", False))
            event_kind = str(getattr(lesson, "event_kind", "") or "")

            if is_all_day:
                day = _parse_date(lesson.date_at)
                if day is None:
                    continue
                ev_start: date | datetime = day
                ev_end: date | datetime = day + timedelta(days=1)
            else:
                start = _combine_local(lesson.date_at, lesson.start_time)
                end = _combine_local(lesson.date_at, lesson.end_time)
                if start is None or end is None:
                    continue
                ev_start = start
                ev_end = end

            default_title = tr(lang, "event") if is_all_day else tr(lang, "lesson")
            summary = lesson.subject_name or lesson.event or default_title
            if lesson.is_canceled:
                summary = f"[{tr(lang, 'canceled')}] {summary}"
            elif lesson.is_added:
                summary = f"[{tr(lang, 'added')}] {summary}"
            elif lesson.is_class_absence:
                summary = f"[{tr(lang, 'replaced')}] {summary}"
            elif lesson.is_substitution:
                summary = f"[{tr(lang, 'sub')}] {summary}"
            elif is_extra:
                summary = f"[{tr(lang, 'additional')}] {summary}"
            elif event_kind == "trip" and not summary.lower().startswith(
                ("wycieczka", "trip", "екскурсія", "экскурсия")
            ):
                summary = f"[{tr(lang, 'trip')}] {summary}"

            orig_parts = [
                p
                for p in (
                    lesson.original_subject_name,
                    lesson.original_teacher_name,
                    (
                        f"{tr(lang, 'room')} {lesson.original_room_code}"
                        if lesson.original_room_code
                        else ""
                    ),
                )
                if p
            ]
            replaces_str = (
                f"{tr(lang, 'replaces')}: {', '.join(orig_parts)}"
                if orig_parts
                else ""
            )
            reason = lesson.change_reason if lesson.change_reason != lesson.subject_name else ""
            note = lesson.change_note if lesson.change_note != lesson.subject_name else ""
            extra_event = lesson.event if lesson.event != lesson.subject_name else ""
            desc_parts = [
                p
                for p in (
                    lesson.teacher_name,
                    lesson.class_name,
                    extra_event,
                    reason,
                    note,
                    replaces_str,
                )
                if p
            ]
            events.append(
                CalendarEvent(
                    start=ev_start,
                    end=ev_end,
                    summary=summary,
                    location=lesson.room_code or None,
                    description=" | ".join(desc_parts) if desc_parts else None,
                )
            )
        events.sort(key=_event_sort_key)
        return events

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        today = now.date()
        for ev in self._build_events():
            if isinstance(ev.end, datetime):
                if ev.end >= now:
                    return ev
            elif isinstance(ev.end, date):
                if ev.end > today:
                    return ev
        return None

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        start_d = start_date.date()
        end_d = end_date.date()
        result: list[CalendarEvent] = []
        for ev in self._build_events():
            if isinstance(ev.start, datetime) and isinstance(ev.end, datetime):
                if ev.end >= start_date and ev.start <= end_date:
                    result.append(ev)
            elif isinstance(ev.start, date) and isinstance(ev.end, date):
                if ev.end > start_d and ev.start <= end_d:
                    result.append(ev)
        return result


class EduVulcanExamsCalendar(EduVulcanEntity, CalendarEntity):
    """Calendar entity representing upcoming exams."""

    def __init__(self, coordinator: EduVulcanDataUpdateCoordinator, pupil_id: str) -> None:
        super().__init__(coordinator, pupil_id, "exams")

    def _build_events(self) -> list[CalendarEvent]:
        snap = self.snapshot
        if snap is None:
            return []
        lang = get_lang(self.coordinator)
        events: list[CalendarEvent] = []
        for exam in snap.exams:
            day = _parse_date(exam.deadline_at)
            if day is None:
                continue
            summary = f"{exam.subject_name}: {exam.exam_type}".strip(": ")
            events.append(
                CalendarEvent(
                    start=day,
                    end=day,
                    summary=summary or tr(lang, "exam"),
                    description=exam.content or None,
                )
            )
        events.sort(key=lambda e: e.start)
        return events

    @property
    def event(self) -> CalendarEvent | None:
        today = dt_util.now().date()
        for ev in self._build_events():
            if isinstance(ev.start, date) and ev.start >= today:
                return ev
        return None

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        start_d = start_date.date()
        end_d = end_date.date()
        return [
            ev
            for ev in self._build_events()
            if isinstance(ev.start, date) and start_d <= ev.start <= end_d
        ]
