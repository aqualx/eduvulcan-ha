"""Lightweight backend localization helpers for eduVULCAN entities."""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGS = ("en", "pl", "uk", "ru")

LABELS: dict[str, dict[str, str]] = {
    "en": {
        "event": "Event",
        "lesson": "Lesson",
        "canceled": "Canceled",
        "added": "Added",
        "replaced": "Replaced",
        "sub": "Sub",
        "additional": "Additional",
        "trip": "Trip",
        "room": "Room",
        "replaces": "Replaces",
        "exam": "Exam",
        "message": "Message",
        "absence": "Absence",
        "due": "Due",
        "homework": "Homework",
    },
    "pl": {
        "event": "Wydarzenie",
        "lesson": "Lekcja",
        "canceled": "Odwołane",
        "added": "Dodane",
        "replaced": "Zastąpione",
        "sub": "Zastępstwo",
        "additional": "Dodatkowe",
        "trip": "Wycieczka",
        "room": "Sala",
        "replaces": "Zamiast",
        "exam": "Sprawdzian",
        "message": "Wiadomość",
        "absence": "Nieobecność",
        "due": "Termin",
        "homework": "Zadanie domowe",
    },
    "uk": {
        "event": "Подія",
        "lesson": "Урок",
        "canceled": "Скасовано",
        "added": "Додано",
        "replaced": "Замінено",
        "sub": "Заміна",
        "additional": "Додаткові",
        "trip": "Екскурсія",
        "room": "Кабінет",
        "replaces": "Замість",
        "exam": "Контрольна",
        "message": "Повідомлення",
        "absence": "Відсутність",
        "due": "Термін",
        "homework": "Домашнє завдання",
    },
    "ru": {
        "event": "Событие",
        "lesson": "Урок",
        "canceled": "Отменено",
        "added": "Добавлено",
        "replaced": "Заменено",
        "sub": "Замена",
        "additional": "Дополнительные",
        "trip": "Экскурсия",
        "room": "Кабинет",
        "replaces": "Вместо",
        "exam": "Контрольная",
        "message": "Сообщение",
        "absence": "Отсутствие",
        "due": "Срок",
        "homework": "Домашнее задание",
    },
}


def get_lang(coordinator: Any) -> str:
    """Resolve Home Assistant language to one of en, pl, uk, ru."""
    raw = (getattr(getattr(coordinator, "hass", None), "config", None) and getattr(coordinator.hass.config, "language", "") or "").lower()
    for code in ("pl", "uk", "ru"):
        if raw.startswith(code):
            return code
    return "en"


def tr(lang: str, key: str) -> str:
    """Return localized label for key."""
    return LABELS.get(lang, LABELS["en"]).get(key, LABELS["en"][key])
