"""Base entity for eduVULCAN."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import EduVulcanDataUpdateCoordinator, StudentSnapshot


class EduVulcanEntity(CoordinatorEntity[EduVulcanDataUpdateCoordinator]):
    """Base entity linked to a student device."""

    _attr_has_entity_name = True
    _unrecorded_attributes = frozenset(
        {
            "messages",
            "by_subject",
            "markdown",
            "lessons",
            "changes",
            "recent_log",
            "unjustified_absences",
            "today_topics",
            "exams",
            "grades",
            "subject_averages",
        }
    )

    def __init__(
        self,
        coordinator: EduVulcanDataUpdateCoordinator,
        pupil_id: str,
        key: str,
    ) -> None:
        super().__init__(coordinator)
        self._pupil_id = pupil_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{pupil_id}_{key}"
        self._attr_translation_key = key

        student = coordinator.data[pupil_id].student
        model_unit = student.constituent_short or student.unit_name
        model = f"{student.class_name} ({model_unit})".strip() if model_unit else student.class_name
        self._attr_device_info = DeviceInfo(
            entry_type=DeviceEntryType.SERVICE,
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_{pupil_id}")},
            name=f"{student.first_name} {student.last_name}".strip(),
            manufacturer="eduVULCAN",
            model=model,
            sw_version=student.api_version or None,
            serial_number=str(student.pupil_number) if student.pupil_number is not None else None,
            configuration_url=student.portal_url,
        )

    @property
    def snapshot(self) -> StudentSnapshot | None:
        return self.coordinator.data.get(self._pupil_id)

    @property
    def available(self) -> bool:
        return super().available and self.snapshot is not None
