"""To-Do platform for eduVULCAN homework."""

from __future__ import annotations

from datetime import date

from homeassistant.components.todo import TodoItem, TodoItemStatus, TodoListEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import EduVulcanConfigEntry
from .coordinator import EduVulcanDataUpdateCoordinator
from .entity import EduVulcanEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EduVulcanConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up eduVULCAN homework to-do lists from config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        EduVulcanHomeworkTodoList(coordinator, pupil_id)
        for pupil_id in coordinator.data
    )


class EduVulcanHomeworkTodoList(EduVulcanEntity, TodoListEntity):
    """Read-only To-Do list of upcoming homework."""

    def __init__(self, coordinator: EduVulcanDataUpdateCoordinator, pupil_id: str) -> None:
        super().__init__(coordinator, pupil_id, "homework")

    @property
    def todo_items(self) -> list[TodoItem] | None:
        snap = self.snapshot
        if snap is None:
            return None
        is_pl = (
            getattr(self.coordinator.hass.config, "language", "") or ""
        ).lower().startswith("pl")
        today = dt_util.now().date()
        items: list[TodoItem] = []
        for hw in snap.homework:
            due: date | None = None
            if hw.deadline_at:
                try:
                    due = date.fromisoformat(hw.deadline_at[:10])
                except ValueError:
                    due = None
            status = (
                TodoItemStatus.COMPLETED
                if due is not None and due < today
                else TodoItemStatus.NEEDS_ACTION
            )
            summary = (
                f"{hw.subject_name}: {hw.content}"
                if hw.subject_name and hw.content
                else (hw.content or hw.subject_name or ("Zadanie domowe" if is_pl else "Homework"))
            )
            items.append(
                TodoItem(
                    uid=str(hw.id),
                    summary=summary,
                    status=status,
                    due=due,
                    description=hw.creator_name or None,
                )
            )
        return items
