"""Sensor platform for eduVULCAN."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import html
import re
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util, slugify

from . import EduVulcanConfigEntry
from .const import CONF_PER_SUBJECT_SENSORS, DEFAULT_PER_SUBJECT_SENSORS
from .coordinator import EduVulcanDataUpdateCoordinator, StudentSnapshot
from .entity import EduVulcanEntity


def _parse_lesson_start(date_at: str, start_time: str) -> datetime | None:
    if not date_at or not start_time:
        return None
    try:
        dt = datetime.strptime(f"{date_at[:10]} {start_time[:5]}", "%Y-%m-%d %H:%M")
        return dt.replace(tzinfo=dt_util.get_default_time_zone())
    except ValueError:
        return None


def _subject_position(grade: Any) -> int:
    col = grade.raw.get("Column") or {}
    subj = col.get("Subject") or {}
    pos = subj.get("Position")
    return int(pos) if pos is not None else 9999


def _ordered_subjects(snap: StudentSnapshot) -> list[str]:
    positions: dict[str, int] = {}
    for g in snap.grades:
        name = g.subject_name or "Other"
        pos = _subject_position(g)
        if name not in positions or pos < positions[name]:
            positions[name] = pos
    return sorted(positions, key=lambda name: (positions[name], name))


def _format_grade_display(g: Any) -> tuple[str, str]:
    """Return (display_content, remaining_comment) avoiding redundant %, +, - suffixes."""
    content = (g.content or "").strip()
    content_raw = (g.content_raw or "").strip()
    comment = (g.comment or "").strip()

    if comment in ("%", "+", "-") and content:
        return f"{content}{comment}", ""
    if content_raw and comment and comment in content_raw:
        return content_raw, ""
    return (content or content_raw), comment


def _format_short_date(iso_str: str) -> str:
    if not iso_str or len(iso_str) < 10:
        return ""
    try:
        return datetime.strptime(iso_str[:10], "%Y-%m-%d").strftime("%d/%m/%y")
    except ValueError:
        return iso_str[:10]


def _grade_numeric(g: Any) -> float | None:
    if getattr(g, "normalized_value", None) is not None:
        return float(g.normalized_value)
    return float(g.value) if g.value is not None and 1.0 <= g.value <= 6.0 else None


def _weighted_avg(grades: list[Any]) -> float | None:
    weighted_vals = [
        (_grade_numeric(g), g.weight)
        for g in grades
        if _grade_numeric(g) is not None
    ]
    if not weighted_vals:
        return None
    weighted_sum = sum(v * w for v, w in weighted_vals if w > 0)
    weight_total = sum(w for _, w in weighted_vals if w > 0)
    if weight_total > 0:
        return round(weighted_sum / weight_total, 2)
    return round(sum(v for v, _ in weighted_vals) / len(weighted_vals), 2)


def _grades_by_subject_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    grouped: dict[str, list[Any]] = defaultdict(list)
    for g in snap.grades:
        grouped[g.subject_name or "Other"].append(g)

    by_subject: dict[str, list[dict[str, Any]]] = {}
    subject_averages: dict[str, float] = {}
    subject_pluses: dict[str, int] = {}
    subject_minuses: dict[str, int] = {}
    md_lines: list[str] = []
    for subj in _ordered_subjects(snap):
        ordered_grades = sorted(grouped[subj], key=lambda g: (g.created_at, g.id))
        subj_avg = _weighted_avg(ordered_grades)
        if subj_avg is not None:
            subject_averages[subj] = subj_avg
        pluses = sum(getattr(g, "plus_count", 0) for g in ordered_grades)
        minuses = sum(getattr(g, "minus_count", 0) for g in ordered_grades)
        if pluses:
            subject_pluses[subj] = pluses
        if minuses:
            subject_minuses[subj] = minuses
        items: list[dict[str, Any]] = []
        md_lines.append(f"**{subj}**")
        for g in ordered_grades:
            display, comment = _format_grade_display(g)
            short_date = _format_short_date(g.created_at)
            items.append(
                {
                    "content": display,
                    "value": _grade_numeric(g),
                    "weight": g.weight,
                    "category": g.category_name,
                    "column": g.column_name,
                    "teacher": g.creator_name,
                    "comment": comment,
                    "date": short_date,
                    "created_at": g.created_at,
                    "plus_count": getattr(g, "plus_count", 0),
                    "minus_count": getattr(g, "minus_count", 0),
                }
            )
            line = f"- **{display}** ({short_date})"
            if comment:
                line += f" — {comment}"
            md_lines.append(line)
        md_lines.append("")
        by_subject[subj] = items

    by_month: dict[str, list[Any]] = defaultdict(list)
    by_week: dict[str, list[Any]] = defaultdict(list)
    distribution: dict[str, int] = defaultdict(int)
    descriptive_count = 0
    for g in snap.grades:
        num_val = _grade_numeric(g)
        if num_val is not None:
            distribution[str(int(round(num_val)))] += 1
        else:
            descriptive_count += 1
        if g.created_at and len(g.created_at) >= 10:
            by_month[g.created_at[:7]].append(g)
            try:
                dt = datetime.strptime(g.created_at[:10], "%Y-%m-%d")
                iso_year, iso_week, _ = dt.isocalendar()
                by_week[f"{iso_year}-W{iso_week:02d}"].append(g)
            except ValueError:
                pass

    monthly = [
        {"period": k, "count": len(by_month[k]), "average": _weighted_avg(by_month[k])}
        for k in sorted(by_month)[-6:]
    ]
    weekly = [
        {"period": k, "count": len(by_week[k]), "average": _weighted_avg(by_week[k])}
        for k in sorted(by_week)[-8:]
    ]

    cumulative_monthly: list[dict[str, Any]] = []
    running_by_subj: dict[str, list[Any]] = defaultdict(list)
    running_count = 0
    for month_key in sorted(by_month):
        for g in by_month[month_key]:
            running_by_subj[g.subject_name or "Other"].append(g)
            running_count += 1
        subj_avgs_so_far = [
            avg
            for items in running_by_subj.values()
            if (avg := _weighted_avg(items)) is not None
        ]
        cum_avg = (
            round(sum(subj_avgs_so_far) / len(subj_avgs_so_far), 2)
            if subj_avgs_so_far
            else None
        )
        cumulative_monthly.append(
            {"period": month_key, "count": running_count, "average": cum_avg}
        )
    cumulative_monthly = cumulative_monthly[-6:]

    by_day_grades: dict[str, list[Any]] = defaultdict(list)
    for g in sorted(snap.grades, key=lambda gr: (gr.created_at, gr.id)):
        if g.created_at and len(g.created_at) >= 10 and _grade_numeric(g) is not None:
            by_day_grades[g.created_at[:10]].append(g)

    cumulative_history: list[dict[str, Any]] = []
    day_running: dict[str, list[Any]] = defaultdict(list)
    day_count = 0
    for day_key in sorted(by_day_grades):
        for g in by_day_grades[day_key]:
            day_running[g.subject_name or "Other"].append(g)
            day_count += 1
        avgs_so_far = [
            avg
            for items in day_running.values()
            if (avg := _weighted_avg(items)) is not None
        ]
        if avgs_so_far:
            cumulative_history.append(
                {
                    "date": day_key,
                    "average": round(sum(avgs_so_far) / len(avgs_so_far), 2),
                    "count": day_count,
                }
            )

    monthly_avgs = [m["average"] for m in monthly if m["average"] is not None]
    trend_delta = (
        round(monthly_avgs[-1] - monthly_avgs[-2], 2)
        if len(monthly_avgs) >= 2
        else None
    )

    high_grade_streak = 0
    for g in sorted(snap.grades, key=lambda gr: (gr.created_at, gr.id), reverse=True):
        num_val = _grade_numeric(g)
        if num_val is None:
            continue
        if num_val >= 5.0:
            high_grade_streak += 1
        else:
            break

    best_subject = None
    if subject_averages:
        best_name = max(subject_averages, key=lambda k: subject_averages[k])
        best_subject = {"name": best_name, "average": subject_averages[best_name]}

    needs_attention = [
        {"name": k, "average": v}
        for k, v in sorted(subject_averages.items(), key=lambda kv: kv[1])
        if v < 4.0
    ]

    official_averages: dict[str, Any] = {}
    for row in snap.grades_average:
        subj_obj = row.get("Subject") or {}
        sname = subj_obj.get("Name") or ""
        avg_val = row.get("Average")
        if sname and avg_val is not None:
            official_averages[sname] = avg_val

    summary_by_subject: dict[str, dict[str, Any]] = {}
    for row in snap.grades_summary:
        subj_obj = row.get("Subject") or {}
        sname = subj_obj.get("Name") or ""
        if sname:
            summary_by_subject[sname] = {
                "predicted": row.get("Entry_1") or "",
                "final": row.get("Entry_2") or "",
            }

    overall_subject_average = (
        round(sum(subject_averages.values()) / len(subject_averages), 2)
        if subject_averages
        else None
    )

    return {
        "by_subject": by_subject,
        "summary_by_subject": summary_by_subject,
        "analytics": {
            "overall_average": _weighted_avg(snap.grades),
            "overall_subject_average": overall_subject_average,
            "trend_delta": trend_delta,
            "high_grade_streak": high_grade_streak,
            "best_subject": best_subject,
            "needs_attention": needs_attention,
            "subject_averages": subject_averages,
            "subject_pluses": subject_pluses,
            "subject_minuses": subject_minuses,
            "official_averages": official_averages,
            "monthly": monthly,
            "weekly": weekly,
            "cumulative_monthly": cumulative_monthly,
            "cumulative_history": cumulative_history,
            "distribution": dict(sorted(distribution.items())),
            "descriptive_count": descriptive_count,
        },
        "markdown": "\n".join(md_lines).strip(),
    }


def _latest_grade_value(snap: StudentSnapshot) -> str | None:
    if not snap.grades:
        return None
    latest = max(snap.grades, key=lambda g: (g.created_at, g.id))
    return latest.content or latest.content_raw or None


def _latest_grade_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    if not snap.grades:
        return {}
    ordered = sorted(snap.grades, key=lambda g: (g.created_at, g.id), reverse=True)
    latest = ordered[0]
    return {
        "subject": latest.subject_name,
        "weight": latest.weight,
        "comment": latest.comment,
        "category": latest.category_name,
        "column": latest.column_name,
        "teacher": latest.creator_name,
        "created_at": latest.created_at,
        "recent": [
            {"subject": g.subject_name, "content": g.content, "created_at": g.created_at}
            for g in ordered[:5]
        ],
    }


def _next_lesson_value(snap: StudentSnapshot) -> str | None:
    now = dt_util.now()
    upcoming = []
    for lesson in snap.schedule:
        if lesson.is_canceled or getattr(lesson, "is_all_day", False):
            continue
        start_dt = _parse_lesson_start(lesson.date_at, lesson.start_time)
        if start_dt is not None and start_dt >= now:
            upcoming.append((start_dt, lesson))
    if not upcoming:
        return None
    upcoming.sort(key=lambda pair: pair[0])
    _, nxt = upcoming[0]
    return f"{nxt.subject_name} ({nxt.start_time})" if nxt.subject_name else nxt.start_time


def _next_lesson_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    now = dt_util.now()
    today_str = now.strftime("%Y-%m-%d")
    upcoming = []
    upcoming_list: list[dict[str, Any]] = []
    for lesson in sorted(
        snap.schedule,
        key=lambda l: (
            l.date_at[:10],
            0 if getattr(l, "is_all_day", False) else 1,
            l.start_time,
            l.position,
        ),
    ):
        is_all_day = bool(getattr(lesson, "is_all_day", False)) or (
            not lesson.start_time and not lesson.end_time
        )
        is_extra = bool(getattr(lesson, "is_extra", False))
        event_kind = str(getattr(lesson, "event_kind", "") or "")
        start_dt = None if is_all_day else _parse_lesson_start(lesson.date_at, lesson.start_time)
        if lesson.date_at[:10] >= today_str:
            item: dict[str, Any] = {
                "date": lesson.date_at[:10],
                "start_time": lesson.start_time,
                "end_time": lesson.end_time,
                "subject": lesson.subject_name,
                "room": lesson.room_code,
                "teacher": lesson.teacher_name,
                "is_substitution": lesson.is_substitution,
                "is_canceled": lesson.is_canceled,
                "is_added": lesson.is_added,
                "is_class_absence": lesson.is_class_absence,
                "is_extra": is_extra,
                "is_all_day": is_all_day,
            }
            if event_kind:
                item["event_kind"] = event_kind
            if lesson.change_reason:
                item["change_reason"] = lesson.change_reason
            if lesson.change_note:
                item["change_note"] = lesson.change_note
            if lesson.original_subject_name:
                item["original_subject"] = lesson.original_subject_name
            if lesson.original_teacher_name:
                item["original_teacher"] = lesson.original_teacher_name
            if lesson.original_room_code:
                item["original_room"] = lesson.original_room_code
            if lesson.event:
                item["event"] = lesson.event
            if lesson.group_name:
                item["group"] = lesson.group_name
            upcoming_list.append(item)
        if not lesson.is_canceled and not is_all_day and start_dt is not None and start_dt >= now:
            upcoming.append((start_dt, lesson))
    attrs: dict[str, Any] = {
        "lessons": upcoming_list[:120],
        "changes": [
            {
                "date": l["date"],
                "start_time": l["start_time"],
                "end_time": l["end_time"],
                "subject": l["subject"],
                "teacher": l["teacher"],
                "room": l["room"],
                "is_canceled": l["is_canceled"],
                "is_added": l["is_added"],
                "is_substitution": l["is_substitution"],
                "is_class_absence": l["is_class_absence"],
                "reason": l.get("change_reason", ""),
                "note": l.get("change_note", ""),
            }
            for l in upcoming_list
            if l["is_canceled"] or l["is_added"] or l["is_substitution"] or l["is_class_absence"]
        ],
    }
    if upcoming:
        upcoming.sort(key=lambda pair: pair[0])
        _, nxt = upcoming[0]
        attrs.update(
            {
                "date": nxt.date_at,
                "start_time": nxt.start_time,
                "end_time": nxt.end_time,
                "room": nxt.room_code,
                "teacher": nxt.teacher_name,
                "is_substitution": nxt.is_substitution,
                "change_reason": nxt.change_reason or None,
                "change_note": nxt.change_note or None,
            }
        )
    return attrs


_HTML_BREAK_RE = re.compile(r"<\s*br\s*/?>|</\s*(?:p|div|li|tr|h[1-6])\s*>", re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _html_to_text(raw_html: str) -> str:
    text = _HTML_BREAK_RE.sub("\n", raw_html or "")
    text = _HTML_TAG_RE.sub("", text)
    text = html.unescape(text).replace("\xa0", " ")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _unread_messages_value(snap: StudentSnapshot) -> int:
    return sum(1 for m in snap.messages if not m.is_read)


def _unread_messages_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    ordered = sorted(
        snap.messages,
        key=lambda m: (m.sent_at or "", m.id),
        reverse=True,
    )
    unread = [m for m in ordered if not m.is_read]
    recent_msgs = [
        {
            "id": m.id,
            "thread_key": m.thread_key,
            "subject": m.subject,
            "content": _html_to_text(m.content)[:1500],
            "sender": m.sender_name,
            "sent_at": m.sent_at,
            "is_read": m.is_read,
            "importance": m.importance,
            "withdrawn": m.withdrawn,
        }
        for m in ordered[:20]
    ]
    attrs: dict[str, Any] = {
        "total_messages": len(snap.messages),
        "messages": recent_msgs,
    }
    if unread:
        latest = unread[0]
        attrs.update(
            {
                "latest_subject": latest.subject,
                "latest_sender": latest.sender_name,
                "latest_sent_at": latest.sent_at,
            }
        )
    return attrs


def _attendance_today_value(snap: StudentSnapshot) -> int:
    today_str = dt_util.now().strftime("%Y-%m-%d")
    return sum(1 for a in snap.attendance if a.day_at[:10] == today_str and a.is_present)


def _attendance_today_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    today_str = dt_util.now().strftime("%Y-%m-%d")
    today_records = [a for a in snap.attendance if a.day_at[:10] == today_str]
    win_present = sum(1 for a in snap.attendance if a.is_present)
    win_absent = sum(1 for a in snap.attendance if a.is_absent)
    win_late = sum(1 for a in snap.attendance if a.is_late)
    win_justified = sum(1 for a in snap.attendance if a.is_justified)
    total_tracked = win_present + win_absent
    rate_percent = round((win_present / total_tracked) * 100, 1) if total_tracked > 0 else 100.0

    unjustified = [
        {
            "date": a.day_at[:10],
            "lesson_number": a.lesson_number,
            "start_time": a.start_time,
            "subject": a.subject_name,
            "presence": a.presence_name,
        }
        for a in sorted(snap.attendance, key=lambda r: (r.day_at, r.lesson_number), reverse=True)
        if a.is_absent and not a.is_justified
    ]

    today_topics = [
        {
            "lesson_number": a.lesson_number,
            "start_time": a.start_time,
            "subject": a.subject_name,
            "topic": a.topic,
            "teacher": a.teacher_name,
            "presence": a.presence_name,
        }
        for a in sorted(today_records, key=lambda r: (r.lesson_number, r.start_time))
    ]

    by_day_absences: dict[str, int] = defaultdict(int)
    for a in snap.attendance:
        if a.day_at:
            day_key = a.day_at[:10]
            if day_key not in by_day_absences:
                by_day_absences[day_key] = 0
            if a.is_absent:
                by_day_absences[day_key] += 1

    perfect_streak_days = 0
    for day_key in sorted(by_day_absences, reverse=True):
        if by_day_absences[day_key] == 0:
            perfect_streak_days += 1
        else:
            break

    return {
        "present": sum(1 for a in today_records if a.is_present),
        "absent": sum(1 for a in today_records if a.is_absent),
        "late": sum(1 for a in today_records if a.is_late),
        "justified": sum(1 for a in today_records if a.is_justified),
        "today_topics": today_topics,
        "window_days": 30,
        "window_present": win_present,
        "window_absent": win_absent,
        "window_late": win_late,
        "window_justified": win_justified,
        "window_unjustified_absent": len(unjustified),
        "rate_percent": rate_percent,
        "perfect_streak_days": perfect_streak_days,
        "unjustified_absences": unjustified[:20],
        "justifications_enabled": snap.student.has_capability("JUSTIFICATIONS_ENABLED"),
        "portal_url": snap.student.portal_url,
    }


def _student_info_attrs(snap: StudentSnapshot, *, is_pl: bool = False) -> dict[str, Any]:
    s = snap.student
    attrs: dict[str, Any] = {
        "pupil_id": s.pupil_id,
        "pupil_number": s.pupil_number,
        "class_name": s.class_name,
        "school_name": s.unit_name,
        "school_short": s.constituent_short,
        "school_address": s.unit_address,
        "school_type": s.school_type,
        "school_level": s.school_level,
        "unit_symbol": s.unit_symbol,
        "educators": s.educators,
        "school_year_start": s.journal_start_at,
        "school_year_end": s.journal_end_at,
        "capabilities": s.capabilities,
        "portal_url": s.portal_url,
        "api_version": s.api_version,
    }
    cutoff = (dt_util.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    log_items: list[dict[str, str]] = []

    for g in snap.grades:
        ts = g.modified_at or g.created_at or ""
        if ts[:10] >= cutoff:
            display, comment = _format_grade_display(g)
            log_items.append(
                {
                    "timestamp": ts,
                    "kind": "grade",
                    "tab": "grades",
                    "title": f"{g.subject_name}: {display}",
                    "detail": comment or g.column_name or g.category_name or "",
                }
            )

    for m in snap.messages:
        ts = m.sent_at or ""
        if ts[:10] >= cutoff:
            log_items.append(
                {
                    "timestamp": ts,
                    "kind": "message",
                    "tab": "messages",
                    "title": m.subject or ("Wiadomość" if is_pl else "Message"),
                    "detail": m.sender_name or "",
                }
            )

    for l in snap.schedule:
        if (l.is_canceled or l.is_added or l.is_substitution or l.is_class_absence) and (l.date_at or "")[:10] >= cutoff:
            tag = (
                ("Odwołane" if is_pl else "Canceled")
                if l.is_canceled
                else (
                    ("Dodane" if is_pl else "Added")
                    if l.is_added
                    else (
                        ("Zastąpione" if is_pl else "Replaced")
                        if l.is_class_absence
                        else ("Zastępstwo" if is_pl else "Sub")
                    )
                )
            )
            reason = l.change_reason if l.change_reason != l.subject_name else ""
            note = l.change_note if l.change_note != l.subject_name else ""
            replaces_prefix = "Zamiast:" if is_pl else "Replaces"
            detail = reason or note or (
                f"{replaces_prefix} {l.original_subject_name}" if l.original_subject_name else ""
            )
            log_items.append(
                {
                    "timestamp": f"{l.date_at[:10]} {l.start_time or '00:00'}",
                    "kind": "schedule",
                    "tab": "schedule",
                    "title": f"{l.subject_name} ({tag})",
                    "detail": detail,
                }
            )

    for a in snap.attendance:
        if (a.is_absent or a.is_late) and (a.day_at or "")[:10] >= cutoff:
            log_items.append(
                {
                    "timestamp": f"{a.day_at[:10]} {a.start_time or '00:00'}",
                    "kind": "attendance",
                    "tab": "attendance",
                    "title": f"{a.presence_name or ('Nieobecność' if is_pl else 'Absence')}: {a.subject_name}",
                    "detail": (
                        f"{'Lekcja' if is_pl else 'Lesson'} {a.lesson_number}"
                        if a.lesson_number
                        else ""
                    ),
                }
            )

    for e in snap.exams:
        ts = e.modified_at or e.created_at or ""
        if ts[:10] >= cutoff:
            log_items.append(
                {
                    "timestamp": ts,
                    "kind": "exam",
                    "tab": "exams",
                    "title": f"{e.exam_type or ('Sprawdzian' if is_pl else 'Exam')}: {e.subject_name}",
                    "detail": (
                        f"{'Termin' if is_pl else 'Due'} {e.deadline_at[:10]}"
                        if e.deadline_at
                        else e.content
                    ),
                }
            )

    for h in snap.homework:
        ts = h.created_at or ""
        if ts[:10] >= cutoff:
            log_items.append(
                {
                    "timestamp": ts,
                    "kind": "homework",
                    "tab": "homework",
                    "title": f"{'Zadanie domowe' if is_pl else 'Homework'}: {h.subject_name}",
                    "detail": (h.content or "")[:80],
                }
            )

    log_items.sort(key=lambda x: x["timestamp"], reverse=True)
    attrs["recent_log"] = log_items[:50]
    period = s.current_period
    if period is not None:
        attrs["current_period"] = {
            "id": period.id,
            "number": period.number,
            "level": period.level,
            "start_at": period.start_at,
            "end_at": period.end_at,
        }
        if period.start_at and period.end_at:
            try:
                p_start = datetime.strptime(period.start_at[:10], "%Y-%m-%d").date()
                p_end = datetime.strptime(period.end_at[:10], "%Y-%m-%d").date()
                today_d = dt_util.now().date()
                total_days = max(1, (p_end - p_start).days)
                elapsed = max(0, min(total_days, (today_d - p_start).days))
                attrs["term_progress_percent"] = round((elapsed / total_days) * 100, 1)
                attrs["term_days_left"] = max(0, (p_end - today_d).days)
            except ValueError:
                pass
    return {k: v for k, v in attrs.items() if v not in ("", None)}


def _upcoming_exams_value(snap: StudentSnapshot) -> int:
    today_str = dt_util.now().strftime("%Y-%m-%d")
    return sum(1 for e in snap.exams if (e.deadline_at[:10] if e.deadline_at else "") >= today_str)


def _upcoming_exams_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    today_str = dt_util.now().strftime("%Y-%m-%d")
    upcoming = [
        e for e in sorted(snap.exams, key=lambda ex: (ex.deadline_at, ex.id))
        if (e.deadline_at[:10] if e.deadline_at else "") >= today_str
    ]
    return {
        "exams": [
            {
                "id": e.id,
                "subject": e.subject_name,
                "type": e.exam_type,
                "content": e.content,
                "deadline_at": e.deadline_at[:10] if e.deadline_at else "",
                "teacher": e.creator_name,
            }
            for e in upcoming[:30]
        ]
    }


def _subject_averages_map(snap: StudentSnapshot) -> dict[str, float]:
    grouped: dict[str, list[Any]] = defaultdict(list)
    for g in snap.grades:
        grouped[g.subject_name or "Other"].append(g)
    avgs: dict[str, float] = {}
    for subj, items in grouped.items():
        avg = _weighted_avg(items)
        if avg is not None:
            avgs[subj] = avg
    return avgs


def _subjects_average_value(snap: StudentSnapshot) -> float | None:
    avgs = _subject_averages_map(snap)
    if avgs:
        return round(sum(avgs.values()) / len(avgs), 2)
    return _weighted_avg(snap.grades)


def _subjects_average_attrs(snap: StudentSnapshot) -> dict[str, Any]:
    return {
        "all_grades_weighted_average": _weighted_avg(snap.grades),
        "subject_averages": _subject_averages_map(snap),
    }


@dataclass(frozen=True, kw_only=True)
class EduVulcanSensorDescription(SensorEntityDescription):
    """Describe an eduVULCAN sensor."""

    value_fn: Callable[[StudentSnapshot], Any]
    attrs_fn: Callable[[StudentSnapshot], dict[str, Any]] | None = None


SENSORS: tuple[EduVulcanSensorDescription, ...] = (
    EduVulcanSensorDescription(
        key="latest_grade",
        icon="mdi:school",
        value_fn=_latest_grade_value,
        attrs_fn=_latest_grade_attrs,
    ),
    EduVulcanSensorDescription(
        key="grades_count",
        icon="mdi:counter",
        value_fn=lambda snap: len(snap.grades),
        attrs_fn=_grades_by_subject_attrs,
    ),
    EduVulcanSensorDescription(
        key="subjects_average",
        icon="mdi:chart-line",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=_subjects_average_value,
        attrs_fn=_subjects_average_attrs,
    ),
    EduVulcanSensorDescription(
        key="next_lesson",
        icon="mdi:clock-outline",
        value_fn=_next_lesson_value,
        attrs_fn=_next_lesson_attrs,
    ),
    EduVulcanSensorDescription(
        key="unread_messages",
        icon="mdi:email-outline",
        value_fn=_unread_messages_value,
        attrs_fn=_unread_messages_attrs,
    ),
    EduVulcanSensorDescription(
        key="attendance_today",
        icon="mdi:account-check-outline",
        value_fn=_attendance_today_value,
        attrs_fn=_attendance_today_attrs,
    ),
    EduVulcanSensorDescription(
        key="student_info",
        icon="mdi:card-account-details-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda snap: snap.student.class_name or snap.student.unit_symbol or str(snap.student.pupil_id),
        attrs_fn=_student_info_attrs,
    ),
    EduVulcanSensorDescription(
        key="upcoming_exams",
        icon="mdi:file-document-edit-outline",
        value_fn=_upcoming_exams_value,
        attrs_fn=_upcoming_exams_attrs,
    ),
)

LUCKY_SENSOR = EduVulcanSensorDescription(
    key="lucky_number",
    icon="mdi:clover",
    value_fn=lambda snap: (snap.lucky_number or {}).get("Number"),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EduVulcanConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up eduVULCAN sensors from config entry."""
    coordinator = entry.runtime_data
    per_subject = bool(
        entry.options.get(CONF_PER_SUBJECT_SENSORS, DEFAULT_PER_SUBJECT_SENSORS)
    )
    entities: list[SensorEntity] = []

    for pupil_id, snap in coordinator.data.items():
        for desc in SENSORS:
            entities.append(EduVulcanSensor(coordinator, pupil_id, desc))
        if snap.lucky_number_supported:
            entities.append(EduVulcanSensor(coordinator, pupil_id, LUCKY_SENSOR))
        if per_subject:
            for subject_name in _ordered_subjects(snap):
                entities.append(
                    EduVulcanSubjectGradesSensor(coordinator, pupil_id, subject_name)
                )
                entities.append(
                    EduVulcanSubjectAverageSensor(coordinator, pupil_id, subject_name)
                )

    async_add_entities(entities)


class EduVulcanSensor(EduVulcanEntity, SensorEntity):
    """Sensor entity for an eduVULCAN student."""

    entity_description: EduVulcanSensorDescription

    def __init__(
        self,
        coordinator: EduVulcanDataUpdateCoordinator,
        pupil_id: str,
        description: EduVulcanSensorDescription,
    ) -> None:
        super().__init__(coordinator, pupil_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        snap = self.snapshot
        if snap is None:
            return None
        return self.entity_description.value_fn(snap)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        snap = self.snapshot
        if snap is None or self.entity_description.attrs_fn is None:
            return None
        if self.entity_description.key == "student_info":
            is_pl = (
                getattr(self.coordinator.hass.config, "language", "") or ""
            ).lower().startswith("pl")
            return _student_info_attrs(snap, is_pl=is_pl)
        return self.entity_description.attrs_fn(snap)


class EduVulcanSubjectGradesSensor(EduVulcanEntity, SensorEntity):
    """Diagnostic sensor holding all grades for a single subject."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:book-education-outline"

    def __init__(
        self,
        coordinator: EduVulcanDataUpdateCoordinator,
        pupil_id: str,
        subject_name: str,
    ) -> None:
        slug = slugify(subject_name) or "other"
        super().__init__(coordinator, pupil_id, f"grades_{slug}")
        self._subject_name = subject_name
        self._attr_translation_key = "subject_grades"
        self._attr_translation_placeholders = {"subject": subject_name}

    def _subject_grades(self) -> list[Any]:
        snap = self.snapshot
        if snap is None:
            return []
        grades = [g for g in snap.grades if (g.subject_name or "Other") == self._subject_name]
        return sorted(grades, key=lambda g: (g.created_at, g.id))

    @property
    def native_value(self) -> str | None:
        grades = self._subject_grades()
        if not grades:
            return None
        return ", ".join(_format_grade_display(g)[0] for g in grades)[:255]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        grades = self._subject_grades()
        avg = _weighted_avg(grades)
        items: list[dict[str, Any]] = []
        for g in grades:
            display, comment = _format_grade_display(g)
            items.append(
                {
                    "content": display,
                    "value": _grade_numeric(g),
                    "weight": g.weight,
                    "category": g.category_name,
                    "comment": comment,
                    "date": _format_short_date(g.created_at),
                    "created_at": g.created_at,
                }
            )
        attrs: dict[str, Any] = {
            "subject": self._subject_name,
            "count": len(grades),
            "pluses": sum(getattr(g, "plus_count", 0) for g in grades),
            "minuses": sum(getattr(g, "minus_count", 0) for g in grades),
            "grades": items,
        }
        if avg is not None:
            attrs["weighted_average"] = avg
        return attrs


class EduVulcanSubjectAverageSensor(EduVulcanEntity, SensorEntity):
    """Numeric sensor tracking the weighted average for a single subject."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:chart-line"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(
        self,
        coordinator: EduVulcanDataUpdateCoordinator,
        pupil_id: str,
        subject_name: str,
    ) -> None:
        slug = slugify(subject_name) or "other"
        super().__init__(coordinator, pupil_id, f"avg_{slug}")
        self._subject_name = subject_name
        self._attr_translation_key = "subject_average"
        self._attr_translation_placeholders = {"subject": subject_name}

    def _subject_grades(self) -> list[Any]:
        snap = self.snapshot
        if snap is None:
            return []
        return [g for g in snap.grades if (g.subject_name or "Other") == self._subject_name]

    @property
    def native_value(self) -> float | None:
        grades = self._subject_grades()
        return _weighted_avg(grades)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        grades = sorted(self._subject_grades(), key=lambda g: (g.created_at, g.id))
        return {
            "subject": self._subject_name,
            "count": len(grades),
            "pluses": sum(getattr(g, "plus_count", 0) for g in grades),
            "minuses": sum(getattr(g, "minus_count", 0) for g in grades),
            "grades": ", ".join(_format_grade_display(g)[0] for g in grades)[:255],
        }
