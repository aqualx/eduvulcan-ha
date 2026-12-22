# eduVULCAN for Home Assistant

> **Language / Język:** English | [Polski](#wersja-polska)

Native Home Assistant custom integration for **eduVULCAN** (UONET+ mobile API), built on [`eduvulcan-api`](https://pypi.org/project/eduvulcan-api/).

> **Disclaimer:** Unofficial community integration, not affiliated with or endorsed by VULCAN sp. z o.o.

## Features

- **UI Setup & Re-authentication**: Paste your one-time payload from `https://eduvulcan.pl/api/ap` (or a pre-generated `session.json`). Tokens refresh automatically thereafter.
- **Per-Student Devices**: Each selected student becomes a Home Assistant device (with school/class model, API version, pupil number, and portal link) exposing:
  - **Calendars**: `Timetable` (merging canceled, substituted, and additional classes plus all-day holidays, trips, and user events) and `Exams`
  - **To-Do List**: `Homework`
  - **Sensors**: `Latest Grade`, `Grades Count` (with weighted average, monthly/weekly trends, official averages, and predicted/final term grades), `Next Lesson` (skipping canceled and all-day items), `Unread Messages` (sorted newest-first with message content), `Attendance Today` (with 30-day attendance rate, today's lesson topics, and unjustified absences), `Upcoming Exams`, `Lucky Number` (if supported by your tenant), `Student Info` (diagnostic school/class/educator metadata), and optional per-subject grade sensors
- **Event Bus**: Fires `eduvulcan_event` on `grade_added`, `message_received`, `schedule_changed`, `exam_added`, `homework_added`, and `absence_recorded` for automations.
- **Mobile-First Lovelace Card (`custom:eduvulcan-card`)**:
  - **Smart Briefing Strip**: Compact top bar showing `person.*` location status (`At School` / `Home` / `Away`) and the most relevant highlight (next lesson with room number, unread messages, pending homework, or latest grade).
  - **Rich Grade Analytics**: Weighted & overall subject averages, monthly/weekly grade trend charts, cumulative GPA history, subject comparison bars, and predicted/final term grades.
  - **Interactive Schedule & Homework**: Merged lesson slots with `Canceled` / `Added` / `Sub` / `Additional` badges, dedicated all-day event rows (`Holiday` / `Trip` / `Event`), room numbers, teacher names, and direct links to Home Assistant's Calendar and To-Do views.
  - **Multi-Language & Customizable**: Full English, Polish, Ukrainian, and Russian UI, visual card editor, and configurable colors for lesson changes and exam types.

Event payloads include `pupil_id`, `student_key` (tenant-scoped), and `config_entry_id` so automations can distinguish pupils with matching numeric IDs. Entity and device registry IDs are migrated on setup where possible; shared legacy devices may need manual cleanup.

Temporary failures of optional endpoints mark the integration unavailable until the next successful refresh; unsupported optional endpoints remain optional.

## Installation (Home Assistant Marketplace / HACS)

1. Add this repository as a custom repository in Home Assistant Marketplace / HACS (Category: **Integration**).
2. Install **eduVULCAN** and restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration → eduVULCAN**.
4. Log in to `https://eduvulcan.pl` in your browser, open `https://eduvulcan.pl/api/ap` (the page looks blank because the payload is inside `<input type="hidden">`), press `Ctrl+U` (**View Page Source**), copy everything (`Ctrl+A`, `Ctrl+C`), and paste it into the setup form (or paste an already-generated `session.json`).

## Dashboard Cards

### Dedicated eduVULCAN Card (Recommended)
The integration automatically registers **`custom:eduvulcan-card`** in Home Assistant (no manual Lovelace resource setup needed). It supports **English**, **Polish**, **Ukrainian**, and **Russian** translations (automatically following your Home Assistant language, or overridable via `language: en` / `pl` / `uk` / `ru`). Add it from **Add Card → eduVULCAN Card** in the UI, or via YAML:

```yaml
type: custom:eduvulcan-card
# Optional (auto-detects the first student if omitted):
# student_info_entity: sensor.<student>_student_info
# grades_entity: sensor.<student>_grades_count
# person_entity: person.<student>
# title: My Student
# Optional color overrides (also configurable via the visual card editor):
# canceled_color: "#c62828"
# added_color: "#2e7d32"
# sub_color: "#d97706"
# exam_sprawdzian_color: "#c62828"
# exam_kartkowka_color: "#d97706"
# exam_other_color: "#2b59c3"
# exam_colors:
#   Praca klasowa: "#8e24aa"
```

It displays a compact **Smart Briefing Strip** (showing `person.*` location status and the next lesson with room number, or unread messages / homework / latest grade) plus 8 tabs. Highlights and individual subjects are expandable:
- **Grades**: Weighted average gauge, monthly/weekly trend chart, official averages, predicted/final term grades, and clickable subject links.
- **Schedule**: Upcoming lessons merged into one row per time slot, with color-coded `Canceled` / `Added` / `Sub` / `Additional` badges, top-of-day all-day rows (`Holiday` / `Trip` / `Event`), `Replaces: ...` details, groups/events, and a link to `/calendar`.
- **Exams**: Upcoming exams/quizzes with color-coded type badges (configurable per exam type) and a link to `/calendar`.
- **Homework**: Pending and completed assignments with a link to `/todo`.
- **Messages**: Sorted newest-first with expandable message bodies and `Withdrawn` badges.
- **Attendance**: 30-day attendance rate gauge, today's lesson topics, unjustified absences list, and a **Write Excuse in eduVULCAN** link when enabled.
- **Log**: Recent updates across the student's school data.
- **Info**: Term progress, attendance/grade streaks, Latest Grade, and total Grades count.

### Screenshots

#### Grades & Averages
Weighted & overall subject averages, expandable grade lists, and predicted/final term grades.

![Grades & Averages](docs/screenshots/grades.png)

#### Grade Trends
Monthly/weekly grade trend chart and cumulative GPA history over the term.

![Grade Trends](docs/screenshots/grades_2.png)

#### Subject Comparison
Side-by-side subject comparison bars highlighting the strongest subjects.

![Subject Comparison](docs/screenshots/grades_3.png)

#### Schedule & Lesson Changes
Merged daily timetable with room numbers, teacher names, and `Canceled` / `Added` / `Sub` badges.

![Schedule & Lesson Changes](docs/screenshots/schedule.png)

#### Exams
Upcoming exams and quizzes with color-coded type badges and calendar link.

![Exams](docs/screenshots/exams.png)

#### Homework
Pending and completed homework assignments synced with Home Assistant's To-Do list.

![Homework](docs/screenshots/homework.png)

#### Messages
Newest-first inbox with unread indicators and expandable message bodies.

![Messages](docs/screenshots/messages.png)

#### Attendance
30-day attendance rate gauge, today's lesson topics, and unjustified absences.

![Attendance](docs/screenshots/attendance.png)

#### Log
Recent school data updates across the student's profile.

![Log](docs/screenshots/log.png)

#### Info
Term progress, attendance/grade streaks, Latest Grade, and total grades summary.

![Info](docs/screenshots/info.png)

### Blueprints
- **[Child School Attendance Alert (First Lesson Check)](blueprints/automation/school_attendance_alert/school_attendance_alert.yaml)**: Monitors the student's timetable calendar, finds the first non-canceled lesson of the day, waits a configurable grace delay, and alerts if the child (`person.*` / `device_tracker.*`) is not in the school zone. Supports sick-day/holiday bypass switches, persistent notifications, custom alert actions, and late-arrival confirmation.

### Grades (Markdown Card)
Add a **Markdown** card to your dashboard using the pre-rendered `markdown` attribute (ordered by subject):

```yaml
type: markdown
title: Grades
content: "{{ state_attr('sensor.<student>_grades_count', 'markdown') or 'No grades yet.' }}"
```

### Homework (To-Do List Card)
```yaml
type: todo-list
entity: todo.<student>_homework
```

### Historical Grade Averages (Statistics Graph Card)
The integration automatically backfills cumulative historical averages into Home Assistant long-term external statistics (`eduvulcan:pupil_<entry_id>_<tenant_hash>_<pupil_id>_subjects_average` and `eduvulcan:pupil_<entry_id>_<tenant_hash>_<pupil_id>_avg_<subject_slug>`), so you can plot past months in a **Statistics Graph** card. Find the exact IDs in Developer Tools → Statistics. Legacy pupil-ID-only statistics remain available but are no longer updated; update existing graphs to use the new IDs.

```yaml
type: statistic
# or type: statistics-graph
entities:
  - entity: eduvulcan:pupil_<entry_id>_<tenant_hash>_<pupil_id>_subjects_average
stat_types:
  - mean
```

## Testing

### Linux / macOS (`bash`)

```bash
cd eduvulcan-ha
python -m pytest -v
node --check custom_components/eduvulcan/frontend/eduvulcan-card.js
node --test tests/test_card.js
```

### Windows PowerShell (`pwsh`)

```powershell
cd eduvulcan-ha
python -m pytest -v
node --check custom_components/eduvulcan/frontend/eduvulcan-card.js
node --test tests/test_card.js
```

---

## Other Projects

- **[Brainstorm.place](https://brainstorm.place)** — A cognitive assessment and brain-training platform where users practice timed IQ, aptitude, and employer-style tests (such as PwC, Deloitte, and Goldman Sachs tracks), play logic and memory puzzles, and track their performance analytics.

---

# Wersja polska

Natywna integracja niestandardowa Home Assistant dla dziennika **eduVULCAN** (mobilne API UONET+), oparta na bibliotece [`eduvulcan-api`](https://pypi.org/project/eduvulcan-api/).

> **Zastrzeżenie:** Nieoficjalna integracja społecznościowa, niepowiązana ani niewspierana przez VULCAN sp. z o.o.

## Funkcje

- **Konfiguracja i ponowne uwierzytelnianie w UI**: Wklej jednorazową zawartość strony `https://eduvulcan.pl/api/ap` (lub wygenerowany wcześniej plik `session.json`). Tokeny odświeżają się później automatycznie.
- **Osobne urządzenia dla każdego ucznia**: Każdy wybrany uczeń staje się urządzeniem w Home Assistant (z informacją o szkole/klasie, wersji API, numerze w dzienniku i linkiem do portalu) udostępniającym:
  - **Kalendarze**: `Plan lekcji` (łączący odwołane, zastąpione i dodatkowe zajęcia oraz całodniowe dni wolne, wycieczki i własne wydarzenia) oraz `Sprawdziany`
  - **Listę zadań (To-Do)**: `Zadania domowe`
  - **Sensory**: `Ostatnia ocena`, `Liczba ocen` (ze średnią ważoną, trendami miesięcznymi/tygodniowymi, oficjalnymi średnimi oraz ocenami przewidywanymi/końcowymi), `Następna lekcja` (pomijająca odwołane lekcje i wydarzenia całodniowe), `Nieprzeczytane wiadomości` (posortowane od najnowszych wraz z treścią), `Frekwencja dzisiaj` (z 30-dniowym wskaźnikiem frekwencji, dzisiejszymi tematami i nieusprawiedliwionymi nieobecnościami), `Nadchodzące sprawdziany`, `Szczęśliwy numerek` (jeśli obsługiwany przez szkołę), `Informacje o uczniu` (metadane diagnostyczne) oraz opcjonalne sensory per przedmiot.
- **Szyna zdarzeń (Event Bus)**: Wysyła zdarzenie `eduvulcan_event` przy `grade_added`, `message_received`, `schedule_changed`, `exam_added`, `homework_added` oraz `absence_recorded` do wykorzystania w automatyzacjach.
- **Karta Lovelace (`custom:eduvulcan-card`)**:
  - **Smart Briefing Strip**: Kompaktowy pasek na górze ze statusem lokalizacji `person.*` (`W domu` / `Poza domem`) i najważniejszą informacją (następna lekcja z salą, nieprzeczytane wiadomości, zaległe zadania lub ostatnia ocena).
  - **Analityka ocen**: Średnie ważone i ze średnich przedmiotów, wykresy trendów miesięcznych/tygodniowych, narastająca historia średniej, porównanie przedmiotów oraz oceny przewidywane/końcowe.
  - **Interaktywny plan lekcji i zadania domowe**: Połączone lekcje z oznaczeniami `Odwołane` / `Dodane` / `Zastępstwo` / `Dodatkowe`, wiersze całodniowe (`Wolne` / `Wycieczka` / `Wydarzenie`), numery sal, nauczyciele oraz bezpośrednie linki do Kalendarza i Listy zadań w HA.
  - **Wielojęzyczność i personalizacja**: Pełny interfejs w języku polskim, angielskim, ukraińskim i rosyjskim (`language: pl` / `en` / `uk` / `ru`), wizualny edytor karty oraz konfigurowalne kolory zmian w planie i typów sprawdzianów.

## Instalacja (HACS)

1. Dodaj to repozytorium jako własne repozytorium w HACS (kategoria: **Integration**).
2. Zainstaluj **eduVULCAN** i zrestartuj Home Assistant.
3. Przejdź do **Ustawienia → Urządzenia oraz usługi → Dodaj integrację → eduVULCAN**.
4. Zaloguj się na `https://eduvulcan.pl` w przeglądarce, otwórz `https://eduvulcan.pl/api/ap` (strona wygląda na pustą, bo token jest w ukrytym polu `<input type="hidden">`), naciśnij `Ctrl+U` (**Pokaż źródło strony**), skopiuj wszystko (`Ctrl+A`, `Ctrl+C`) i wklej do formularza konfiguracji (lub wklej gotowy `session.json`).

## Karta na pulpicie (`custom:eduvulcan-card`)

Integracja automatycznie rejestruje kartę **`custom:eduvulcan-card`** w Home Assistant (bez ręcznego dodawania zasobów Lovelace). Dodaj ją przez **Dodaj kartę → eduVULCAN Card** lub w YAML:

```yaml
type: custom:eduvulcan-card
# Opcjonalnie (automatycznie wykrywa pierwszego ucznia, jeśli pominięte):
# student_info_entity: sensor.<uczen>_student_info
# grades_entity: sensor.<uczen>_grades_count
# person_entity: person.<uczen>
# title: Mój Uczeń
# language: pl
```

Zobacz [Zrzuty ekranu](#screenshots) powyżej, aby obejrzeć wszystkie zakładki karty.

### Blueprinty
- **[Alert obecności w szkole (sprawdzenie pierwszej lekcji)](blueprints/automation/school_attendance_alert/school_attendance_alert.yaml)**: Monitoruje kalendarz planu lekcji, znajduje pierwszą nieodwołaną lekcję dnia, odczekuje skonfigurowany czas i wysyła alert, jeśli dziecko (`person.*` / `device_tracker.*`) nie znajduje się w strefie szkoły.

### Historyczne średnie ocen (statystyki długoterminowe)
Integracja automatycznie zapisuje narastającą historię średnich do długoterminowych statystyk zewnętrznych Home Assistant (`eduvulcan:pupil_<entry_id>_<tenant_hash>_<pupil_id>_subjects_average` oraz `eduvulcan:pupil_<entry_id>_<tenant_hash>_<pupil_id>_avg_<subject_slug>`), dzięki czemu można wyświetlać je na karcie **Wykres statystyk**.

## Testowanie

```powershell
cd eduvulcan-ha
python -m pytest -v
node --check custom_components/eduvulcan/frontend/eduvulcan-card.js
node --test tests/test_card.js
```

## Inne projekty

- **[Brainstorm.place](https://brainstorm.place)** — platforma do treningu poznawczego i przygotowania do testów logicznych, IQ oraz rekrutacyjnych (np. PwC, Deloitte, Goldman Sachs) z analizą postępów.
