"""Unit tests for schedule change parsing and merging in eduvulcan.models."""

from __future__ import annotations

from eduvulcan.models import Lesson, ScheduleChange, merge_schedule_changes


def _make_lesson(
    lesson_id: int,
    pos: int,
    start: str,
    end: str,
    subject: str,
    room: str = "",
    teacher: str = "",
    change_type: int | None = None,
    date_at: str = "2026-12-10",
) -> dict:
    return {
        "Id": lesson_id,
        "DateAt": date_at,
        "Room": {"Id": 1, "Code": room} if room else None,
        "TimeSlot": {
            "Id": 10 + pos,
            "Start": start,
            "End": end,
            "Display": f"{start}-{end}",
            "Position": pos,
        },
        "Subject": {"Id": lesson_id, "Name": subject},
        "TeacherPrimary": {"Id": 1, "DisplayName": teacher} if teacher else None,
        "Change": {"Id": 2000 + lesson_id, "Type": change_type}
        if change_type is not None
        else None,
        "Clazz": {"Id": 10, "DisplayName": "4a"},
        "Visible": True,
    }


def _make_change(
    change_id: int,
    schedule_id: int | None,
    change_type: int,
    date_at: str = "2026-12-10",
    reason: str | None = None,
    class_absence: bool = False,
    subject: str | None = None,
    room: str | None = None,
    teacher: str | None = None,
    pos: int | None = None,
    start: str | None = None,
    end: str | None = None,
) -> dict:
    return {
        "Id": change_id,
        "ScheduleId": schedule_id,
        "DateAt": date_at,
        "ChangeDateAt": None,
        "Reason": reason,
        "Event": None,
        "PupilNote": None,
        "Description": None,
        "Room": {"Id": 1, "Code": room} if room else None,
        "TimeSlot": {
            "Id": 10 + (pos or 0),
            "Start": start,
            "End": end,
            "Display": f"{start}-{end}",
            "Position": pos or 0,
        }
        if start and end
        else None,
        "Subject": {"Id": 1, "Name": subject} if subject else None,
        "TeacherPrimary": {"Id": 1, "DisplayName": teacher} if teacher else None,
        "Change": {"Id": change_id, "Type": change_type},
        "Clazz": {"Id": 10, "DisplayName": "4a"},
        "ClassAbsence": class_absence,
    }


def test_class_absence_event_replaces_and_collapses_consecutive_lessons():
    """Verify 4 consecutive Type=4 ClassAbsence lessons collapse into one spanning event."""
    # Unsorted order matching actual eduVULCAN API response (pos 1, 6, 2, 3, 4, 5)
    raw_schedule = [
        _make_lesson(1001, 1, "08:00", "08:45", "Wychowanie fizyczne", "", "Teacher One"),
        _make_lesson(1006, 6, "12:55", "13:40", "Język angielski", "101", "Teacher Two", change_type=1),
        _make_lesson(1002, 2, "08:55", "09:40", "Zajęcia z wychowawcą", "102", "Teacher Three", change_type=4),
        _make_lesson(1003, 3, "09:50", "10:35", "Plastyka", "103", "Teacher Four", change_type=4),
        _make_lesson(1004, 4, "10:45", "11:30", "Język polski", "104", "Teacher Five", change_type=4),
        _make_lesson(1005, 5, "11:50", "12:35", "Przyroda", "105", "Teacher Six", change_type=4),
    ]
    raw_changes = [
        _make_change(2001, 1006, 1),
        _make_change(2002, 1002, 4, reason="Wycieczka szkolna", class_absence=True),
        _make_change(2003, 1003, 4, reason="Wycieczka szkolna", class_absence=True),
        _make_change(2004, 1004, 4, reason="Wycieczka szkolna", class_absence=True),
        _make_change(2005, 1005, 4, reason="Wycieczka szkolna", class_absence=True),
    ]

    schedule = [Lesson.from_hebe(item) for item in raw_schedule]
    merged = merge_schedule_changes(schedule, raw_changes)

    assert len(merged) == 3

    first, trip, canceled = merged
    assert first.subject_name == "Wychowanie fizyczne"
    assert first.start_time == "08:00"
    assert first.end_time == "08:45"
    assert not first.is_canceled and not first.is_added and not first.is_class_absence

    assert trip.subject_name == "Wycieczka szkolna"
    assert trip.start_time == "08:55"
    assert trip.end_time == "12:35"
    assert trip.time_slot_display == "08:55-12:35"
    assert trip.is_class_absence is True
    assert trip.is_substitution is True
    assert trip.is_added is False
    assert trip.is_canceled is False
    assert trip.room_code == ""
    assert trip.teacher_name == ""
    assert (
        trip.original_subject_name
        == "Zajęcia z wychowawcą, Plastyka, Język polski, Przyroda"
    )
    assert trip.original_room_code == ""
    assert trip.original_teacher_name == ""

    assert canceled.subject_name == "Język angielski"
    assert canceled.is_canceled is True
    assert canceled.is_added is False


def test_single_slot_class_absence_preserves_original_details():
    raw_schedule = [
        _make_lesson(101, 2, "08:55", "09:40", "Matematyka", "102", "Teacher Seven", change_type=4),
    ]
    raw_changes = [
        _make_change(201, 101, 4, reason="Apel szkolny", class_absence=True),
    ]
    merged = merge_schedule_changes([Lesson.from_hebe(x) for x in raw_schedule], raw_changes)

    assert len(merged) == 1
    lesson = merged[0]
    assert lesson.subject_name == "Apel szkolny"
    assert lesson.is_class_absence is True
    assert lesson.is_substitution is True
    assert lesson.is_added is False
    assert lesson.original_subject_name == "Matematyka"
    assert lesson.original_room_code == "102"
    assert lesson.original_teacher_name == "Teacher Seven"


def test_class_absence_without_title_falls_back_to_canceled():
    raw_schedule = [
        _make_lesson(101, 2, "08:55", "09:40", "Matematyka", "102", "Teacher Seven", change_type=4),
    ]
    raw_changes = [
        _make_change(201, 101, 4, reason=None, class_absence=True),
    ]
    merged = merge_schedule_changes([Lesson.from_hebe(x) for x in raw_schedule], raw_changes)

    assert len(merged) == 1
    lesson = merged[0]
    assert lesson.subject_name == "Matematyka"
    assert lesson.is_canceled is True
    assert lesson.is_substitution is False
    assert lesson.is_added is False


def test_non_consecutive_class_absences_do_not_merge():
    raw_schedule = [
        _make_lesson(101, 2, "08:55", "09:40", "Plastyka", "103", "Teacher Four", change_type=4),
        _make_lesson(102, 3, "09:50", "10:35", "Historia", "106", "Teacher Eight"),
        _make_lesson(103, 4, "10:45", "11:30", "Przyroda", "105", "Teacher Six", change_type=4),
    ]
    raw_changes = [
        _make_change(201, 101, 4, reason="Wycieczka", class_absence=True),
        _make_change(202, 103, 4, reason="Wycieczka", class_absence=True),
    ]
    merged = merge_schedule_changes([Lesson.from_hebe(x) for x in raw_schedule], raw_changes)

    assert len(merged) == 3
    assert merged[0].subject_name == "Wycieczka"
    assert merged[0].start_time == "08:55"
    assert merged[0].end_time == "09:40"
    assert merged[1].subject_name == "Historia"
    assert merged[2].subject_name == "Wycieczka"
    assert merged[2].start_time == "10:45"
    assert merged[2].end_time == "11:30"


def test_unmatched_added_lesson_still_marked_added():
    raw_schedule = [
        _make_lesson(101, 1, "08:00", "08:45", "Wychowanie fizyczne"),
    ]
    raw_changes = [
        _make_change(
            301,
            None,
            2,
            subject="Godzina wychowawcza",
            room="107",
            teacher="Teacher Nine",
            pos=2,
            start="08:55",
            end="09:40",
        ),
    ]
    merged = merge_schedule_changes([Lesson.from_hebe(x) for x in raw_schedule], raw_changes)

    assert len(merged) == 2
    added = merged[1]
    assert added.subject_name == "Godzina wychowawcza"
    assert added.is_added is True
    assert added.is_class_absence is False
    assert added.is_canceled is False


def test_schedule_change_from_hebe_parses_new_fields():
    ch = ScheduleChange.from_hebe(
        {
            "Id": 2002,
            "ScheduleId": 1002,
            "DateAt": "2026-12-10",
            "ChangeDateAt": None,
            "PupilNote": "Zabrac legitymacje",
            "Reason": "Wycieczka szkolna",
            "Change": {"Id": 2002, "Type": 4},
            "ClassAbsence": True,
        }
    )
    assert ch.lesson_date == "2026-12-10"
    assert ch.change_date == ""
    assert ch.note == "Zabrac legitymacje"
    assert ch.reason == "Wycieczka szkolna"
    assert ch.class_absence is True
    assert ch.change_type == 4
