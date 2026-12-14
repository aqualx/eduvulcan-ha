# Child school attendance alert blueprint

A Home Assistant automation blueprint that alerts you when a child has not arrived at their school zone within a customizable delay after their first active lesson of the day starts.

[![Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://github.com/aqualx/home-assistant-blueprints/blob/main/blueprints/automation/school_attendance_alert/school_attendance_alert.yaml)

## Features

- **Automatic first-lesson detection:** Reads today's schedule from a Home Assistant `calendar` entity (such as `calendar.child_school_timetable`) via `calendar.get_events` and triggers only on the earliest active lesson of the day, ignoring later lessons and days with no classes.
- **Canceled lesson handling:** Skips events whose summary contains configurable keywords (default: `[Canceled]`), automatically promoting the next active lesson to be the first lesson of the day.
- **All-day event filtering:** Optionally ignores all-day calendar entries (holidays, trips, reminders).
- **Customizable grace delay:** Waits a configurable number of minutes (default: `10`) after the first lesson starts, canceling silently if the child enters the school zone during that window.
- **Resilient zone detection:** Works with both `person.*` and `device_tracker.*` entities, checking `in_zones`, zone membership attributes, and state name.
- **Optional bypass entities:** Suppress alerts on sick days, remote learning days, or holidays using `input_boolean`, `switch`, or `binary_sensor` entities.
- **Flexible notifications:** Supports `notify.*` entities via `notify.send_message`, optional persistent notifications in the Home Assistant sidebar, customizable title/message templates, and arbitrary custom alert actions.
- **Optional late-arrival follow-up:** Can continue watching after an alert is sent and notify you once the child arrives at school.

## Installation

1. Copy [school_attendance_alert.yaml](school_attendance_alert.yaml) to your Home Assistant config directory:
   ```text
   /config/blueprints/automation/school_attendance_alert/school_attendance_alert.yaml
   ```
2. Reload automations (**Developer Tools -> YAML -> Automations**).
3. Open **Settings -> Automations & Scenes -> Blueprints**, pick **Child School Attendance Alert (First Lesson Check)**, and create an automation.

## Example configuration

| Input | Example value |
| :--- | :--- |
| School Timetable Calendar | `calendar.child_school_timetable` |
| Child Person or Device Tracker | `person.child` |
| School Location Zone | `zone.school` |
| Grace Delay After 1st Lesson Start | `10` minutes |
| Canceled / Ignored Lesson Keywords | `[Canceled]` |
| Notification Entities | `notify.parent_phone`, `notify.parent_tablet` |
