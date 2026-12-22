const CARD_TAG = "eduvulcan-card";
const EDITOR_TAG = "eduvulcan-card-editor";

const DEFAULT_COLORS = {
  canceled_color: "#c62828",
  added_color: "#2e7d32",
  sub_color: "#d97706",
  exam_sprawdzian_color: "#c62828",
  exam_kartkowka_color: "#d97706",
  exam_other_color: "#2b59c3",
};

function safeColor(val, fallback) {
  if (typeof val === "string" && /^#[0-9a-fA-F]{3,8}$/.test(val.trim())) {
    return val.trim();
  }
  return fallback;
}

const TAB_IDS = [
  "grades",
  "schedule",
  "exams",
  "homework",
  "messages",
  "attendance",
  "log",
  "info",
];

function getLang(hass, config) {
  const raw = String(
    config?.language ||
      hass?.language ||
      hass?.locale?.language ||
      (typeof navigator !== "undefined" ? navigator.language : "") ||
      "en"
  ).toLowerCase();
  if (raw.startsWith("pl")) return "pl";
  if (raw.startsWith("uk")) return "uk";
  if (raw.startsWith("ru")) return "ru";
  return "en";
}

function plPlural(n, one, few, many) {
  const abs = Math.abs(Number(n)) || 0;
  if (abs === 1) return one;
  const mod10 = abs % 10;
  const mod100 = abs % 100;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
  return many;
}

function slavicPlural(n, one, few, many) {
  const abs = Math.abs(Number(n)) || 0;
  const mod10 = abs % 10;
  const mod100 = abs % 100;
  if (mod10 === 1 && mod100 !== 11) return one;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
  return many;
}

const STRINGS = {
  en: {
    tab_grades: "Grades",
    tab_schedule: "Schedule",
    tab_exams: "Exams",
    tab_homework: "Homework",
    tab_messages: "Messages",
    tab_attendance: "Attendance",
    tab_log: "Log",
    tab_info: "Info",
    briefing_home: "🏠 Home",
    briefing_away: "📍 Away",
    briefing_next: "Next: {lesson}",
    briefing_unread: "✉️ {count} unread",
    briefing_hw_due: "📝 {count} homework due",
    briefing_latest_grade: "⭐ Latest: {grade}",
    tablist_aria: "eduVULCAN sections",
    kpi_latest_grade: "Latest Grade",
    kpi_grades: "Grades",
    kpi_next_lesson: "Next Lesson",
    kpi_unread: "Unread",
    lucky_header: "Lucky #{num}",
    lucky_banner: "🍀 Today is YOUR Lucky Number (#{num})!",
    milestone_term: "⏳ Term {num}: {pct}% ({days}d left)",
    milestone_att_streak: "🔥 {days}d attendance streak",
    milestone_grade_streak: "🌟 {count}× ≥5 in a row",
    milestone_hw_done: "✅ All homework done!",
    milestone_hw_due: "📝 {count} hw due",
    milestone_next_7d: "📅 Next 7d: {parts}",
    milestone_exams_count: "{count} exam{s}",
    milestone_changes_count: "{count} schedule change{s}",
    no_grades: "No grades recorded yet.",
    no_dated_grades: "No dated numeric grades yet.",
    no_trend_grades: "No dated numeric grades for trend.",
    gpa_history_aria: "Historical Subjects Average",
    gpa_history_tooltip: "{date}: {avg} ({count} grades)",
    trend_chart_aria: "Grade trend chart",
    trend_bar_title: "{period}: avg {avg} ({count} grades)",
    gauge_subjects_avg: "Subjects Avg",
    gauge_weighted_avg: "Weighted Avg",
    gauge_title_full: "Average of subject averages: {overall} | All grades weighted avg: {all} (Click for historical chart)",
    gauge_title_short: "Click for historical chart",
    delta_vs: "vs {prev} ({count}g)",
    honors_yes: "★ Honors (≥4.75)",
    honors_to_go: "{diff} to 4.75",
    other_grades: "Other ×{count}",
    gpa_history_title: "Subjects Avg History ({count} days)",
    sensor_link: "Sensor ↗",
    close_btn: "Close ✕",
    trend_label: "Trend",
    trend_monthly: "Monthly",
    trend_weekly: "Weekly",
    trend_gpa: "GPA",
    trend_gpa_title: "Cumulative Subjects Avg over the term",
    compare_title: "Subject Comparison ({count}) ▾",
    compare_best: "Best: {name} ({avg})",
    compare_click_history: "{subject} (Click for history)",
    compare_track_title: "{subject}: {avg} ({count} grades)",
    pred_title: "Predicted term grade",
    pred_prefix: "pred",
    final_title: "Final term grade",
    final_prefix: "final",
    pluses_title: "Activity pluses",
    minuses_title: "Activity minuses",
    weight_prefix: "weight",
    avg_title: "Click for average history",
    avg_prefix: "avg",
    open_calendar: "Open Calendar →",
    no_lessons: "No upcoming lessons in the current window.",
    unknown: "Unknown",
    lesson: "Lesson",
    tag_canceled: "Canceled",
    tag_added: "Added",
    tag_replaced: "Replaced",
    tag_sub: "Sub",
    tag_extra: "Additional",
    tag_all_day: "All day",
    tag_holiday: "Holiday",
    tag_trip: "Trip",
    tag_event: "Event",
    room_prefix: "Room",
    replaces_prefix: "Replaces:",
    also_prefix: "Also:",
    open_exams_calendar: "Open Exams Calendar →",
    sensor_details: "Sensor details ↗",
    no_exams: "No upcoming exams in the configured window.",
    exam: "Exam",
    hw_not_found: "Homework To-Do entity not found.",
    open_todo: "Open To-Do List →",
    loading_hw: "Loading homework…",
    error_hw: "Could not load homework. Check your connection and try again.",
    retry_hw: "Retry",
    highlights: "Highlights",
    no_hw: "No homework in the configured window.",
    due_prefix: "Due",
    hw_upcoming: "Upcoming",
    hw_completed: "Past / Completed",
    no_messages: "No messages available.",
    translate_title: "Translate to {lang}",
    translate_btn: "Translate",
    copy_title: "Copy message text",
    copy_btn: "Copy",
    copied_btn: "Copied!",
    no_msg_content: "No message content.",
    msg_new: "New",
    msg_withdrawn: "Withdrawn",
    att_not_found: "Attendance entity not found.",
    write_excuse: "Write Excuse in eduVULCAN ↗",
    unjustified_title: "Unjustified Absences ({days}d)",
    absent: "Absent",
    no_unjustified: "No unjustified absences in the last {days} days.",
    today_topics_title: "Today's Lessons & Topics",
    att_gauge_label: "{days}d Attendance",
    att_present: "Present",
    att_absent: "Absent",
    att_late: "Late",
    att_justified: "Justified",
    att_today_label: "Today:",
    att_today_summary: "{present} present • {absent} absent • {late} late • {justified} justified",
    details_link: "Details ↗",
    no_log: "No updates recorded in the last 7 days.",
    log_grade: "Grade",
    log_message: "Message",
    log_schedule: "Schedule",
    log_attendance: "Attendance",
    log_exam: "Exam",
    log_homework: "Homework",
    log_update: "Update",
    log_last_7d: "Last 7 days ({count})",
    ed_student: "Student",
    ed_auto_student: "Auto-detect first student",
    ed_person: "Person (optional, for location)",
    ed_no_person: "None",
    ed_title: "Custom Title (optional)",
    ed_title_ph: "Auto from student name",
    ed_color_canceled: "Schedule: Canceled",
    ed_color_added: "Schedule: Added",
    ed_color_sub: "Schedule: Substitution",
    ed_color_sprawdzian: "Exam: Sprawdzian / Test",
    ed_color_kartkowka: "Exam: Kartkówka / Quiz",
    ed_color_other: "Exam: Other",
    ed_reset_colors: "Reset colors to defaults",
  },
  pl: {
    tab_grades: "Oceny",
    tab_schedule: "Plan lekcji",
    tab_exams: "Sprawdziany",
    tab_homework: "Zadania domowe",
    tab_messages: "Wiadomości",
    tab_attendance: "Frekwencja",
    tab_log: "Dziennik",
    tab_info: "Informacje",
    briefing_home: "🏠 W domu",
    briefing_away: "📍 Poza domem",
    briefing_next: "Następna: {lesson}",
    briefing_unread: "✉️ {count} nieprzeczyt.",
    briefing_hw_due: "📝 {count} zad. dom.",
    briefing_latest_grade: "⭐ Ostatnia: {grade}",
    tablist_aria: "Sekcje eduVULCAN",
    kpi_latest_grade: "Ostatnia ocena",
    kpi_grades: "Oceny",
    kpi_next_lesson: "Następna lekcja",
    kpi_unread: "Nieprzeczytane",
    lucky_header: "Szczęśliwy nr {num}",
    lucky_banner: "🍀 Dziś TWÓJ Szczęśliwy Numerek (#{num})!",
    milestone_term: "⏳ Okres {num}: {pct}% (zostało {days} dn.)",
    milestone_att_streak: "🔥 {days} dn. pełnej frekwencji",
    milestone_grade_streak: "🌟 {count}× ≥5 z rzędu",
    milestone_hw_done: "✅ Wszystkie zadania zrobione!",
    milestone_hw_due: "📝 {count} zad. do zrobienia",
    milestone_next_7d: "📅 Najbliższe 7 dn.: {parts}",
    milestone_exams_count: "{count} sprawdzian{s}",
    milestone_changes_count: "{count} zmian{s} w planie",
    no_grades: "Brak zapisanych ocen.",
    no_dated_grades: "Brak ocen liczbowych z datą.",
    no_trend_grades: "Brak ocen liczbowych do wykresu trendu.",
    gpa_history_aria: "Historia średniej z przedmiotów",
    gpa_history_tooltip: "{date}: {avg} ({count} ocen)",
    trend_chart_aria: "Wykres trendu ocen",
    trend_bar_title: "{period}: śr. {avg} ({count} ocen)",
    gauge_subjects_avg: "Średnia przedm.",
    gauge_weighted_avg: "Średnia ważona",
    gauge_title_full: "Średnia ze średnich przedmiotów: {overall} | Średnia ważona wszystkich ocen: {all} (Kliknij, aby zobaczyć wykres)",
    gauge_title_short: "Kliknij, aby zobaczyć wykres historyczny",
    delta_vs: "wzgl. {prev} ({count} oc.)",
    honors_yes: "★ Pasek (≥4,75)",
    honors_to_go: "brakuje {diff} do 4,75",
    other_grades: "Inne ×{count}",
    gpa_history_title: "Historia średniej ({count} dn.)",
    sensor_link: "Encja ↗",
    close_btn: "Zamknij ✕",
    trend_label: "Trend",
    trend_monthly: "Miesięcznie",
    trend_weekly: "Tygodniowo",
    trend_gpa: "Śr. narast.",
    trend_gpa_title: "Narastająca średnia z przedmiotów w semestrze",
    compare_title: "Porównanie przedmiotów ({count}) ▾",
    compare_best: "Najlepszy: {name} ({avg})",
    compare_click_history: "{subject} (Kliknij, aby zobaczyć historię)",
    compare_track_title: "{subject}: {avg} ({count} ocen)",
    pred_title: "Przewidywana ocena śródroczna/roczna",
    pred_prefix: "prop.",
    final_title: "Ocena końcowa",
    final_prefix: "końc.",
    pluses_title: "Plusy za aktywność",
    minuses_title: "Minusy za aktywność",
    weight_prefix: "waga",
    avg_title: "Kliknij, aby zobaczyć historię średniej",
    avg_prefix: "śr.",
    open_calendar: "Otwórz kalendarz →",
    no_lessons: "Brak nadchodzących lekcji w wybranym oknie.",
    unknown: "Nieznana",
    lesson: "Lekcja",
    tag_canceled: "Odwołane",
    tag_added: "Dodane",
    tag_replaced: "Zastąpione",
    tag_sub: "Zastępstwo",
    tag_extra: "Dodatkowe",
    tag_all_day: "Cały dzień",
    tag_holiday: "Wolne",
    tag_trip: "Wycieczka",
    tag_event: "Wydarzenie",
    room_prefix: "Sala",
    replaces_prefix: "Zamiast:",
    also_prefix: "Również:",
    open_exams_calendar: "Otwórz kalendarz sprawdzianów →",
    sensor_details: "Szczegóły encji ↗",
    no_exams: "Brak nadchodzących sprawdzianów w wybranym oknie.",
    exam: "Sprawdzian",
    hw_not_found: "Nie znaleziono encji zadań domowych (To-Do).",
    open_todo: "Otwórz listę zadań →",
    loading_hw: "Ładowanie zadań domowych…",
    error_hw: "Nie udało się wczytać zadań. Sprawdź połączenie i spróbuj ponownie.",
    retry_hw: "Ponów",
    highlights: "Podsumowanie",
    no_hw: "Brak zadań domowych w wybranym oknie.",
    due_prefix: "Termin",
    hw_upcoming: "Nadchodzące",
    hw_completed: "Minione / Ukończone",
    no_messages: "Brak wiadomości.",
    translate_title: "Przetłumacz na {lang}",
    translate_btn: "Tłumacz",
    copy_title: "Kopiuj treść wiadomości",
    copy_btn: "Kopiuj",
    copied_btn: "Skopiowano!",
    no_msg_content: "Brak treści wiadomości.",
    msg_new: "Nowa",
    msg_withdrawn: "Wycofana",
    att_not_found: "Nie znaleziono encji frekwencji.",
    write_excuse: "Usprawiedliw w eduVULCAN ↗",
    unjustified_title: "Nieusprawiedliwione ({days} dn.)",
    absent: "Nieobecny",
    no_unjustified: "Brak nieusprawiedliwionych nieobecności w ostatnich {days} dniach.",
    today_topics_title: "Dzisiejsze lekcje i tematy",
    att_gauge_label: "Frekwencja ({days} dn.)",
    att_present: "Obecności",
    att_absent: "Nieobecn.",
    att_late: "Spóźnienia",
    att_justified: "Usprawiedl.",
    att_today_label: "Dzisiaj:",
    att_today_summary: "{present} obec. • {absent} nieob. • {late} spóźn. • {justified} uspr.",
    details_link: "Szczegóły ↗",
    no_log: "Brak zmian w ostatnich 7 dniach.",
    log_grade: "Ocena",
    log_message: "Wiadomość",
    log_schedule: "Plan",
    log_attendance: "Frekwencja",
    log_exam: "Sprawdzian",
    log_homework: "Zadanie",
    log_update: "Zmiana",
    log_last_7d: "Ostatnie 7 dni ({count})",
    ed_student: "Uczeń (encja grades_count)",
    ed_auto_student: "Automatycznie pierwszy uczeń",
    ed_title: "Własny tytuł (opcjonalnie)",
    ed_title_ph: "Automatycznie z imienia ucznia",
    ed_color_canceled: "Plan: Odwołane",
    ed_color_added: "Plan: Dodane",
    ed_color_sub: "Plan: Zastępstwo",
    ed_color_sprawdzian: "Sprawdzian / Praca klasowa",
    ed_color_kartkowka: "Kartkówka / Quiz",
    ed_color_other: "Sprawdzian: Inne",
    ed_reset_colors: "Przywróć domyślne kolory",
  },
  uk: {
    tab_grades: "Оцінки",
    tab_schedule: "Розклад",
    tab_exams: "Контрольні",
    tab_homework: "Домашні",
    tab_messages: "Повідомлення",
    tab_attendance: "Відвідуваність",
    tab_log: "Журнал",
    tab_info: "Інфо",
    briefing_home: "🏠 Вдома",
    briefing_away: "📍 Поза домом",
    briefing_next: "Наступний: {lesson}",
    briefing_unread: "✉️ {count} непрочит.",
    briefing_hw_due: "📝 {count} дом. завд.",
    briefing_latest_grade: "⭐ Остання: {grade}",
    tablist_aria: "Розділи eduVULCAN",
    kpi_latest_grade: "Остання оцінка",
    kpi_grades: "Оцінки",
    kpi_next_lesson: "Наступний урок",
    kpi_unread: "Непрочитані",
    lucky_header: "Щасливий №{num}",
    lucky_banner: "🍀 Сьогодні ТВІЙ Щасливий Номер (№{num})!",
    milestone_term: "⏳ Семестр {num}: {pct}% (залишилось {days} дн.)",
    milestone_att_streak: "🔥 {days} дн. повної відвідуваності",
    milestone_grade_streak: "🌟 {count}× ≥5 поспіль",
    milestone_hw_done: "✅ Усі домашні виконано!",
    milestone_hw_due: "📝 {count} дом. завд.",
    milestone_next_7d: "📅 Найближчі 7 дн.: {parts}",
    milestone_exams_count: "{count} контр.{s}",
    milestone_changes_count: "{count} змін у розкладі",
    no_grades: "Оцінок поки немає.",
    no_dated_grades: "Числових оцінок із датою поки немає.",
    no_trend_grades: "Немає числових оцінок із датою для графіка.",
    gpa_history_aria: "Історія середнього балу з предметів",
    gpa_history_tooltip: "{date}: {avg} ({count} оцінок)",
    trend_chart_aria: "Графік динаміки оцінок",
    trend_bar_title: "{period}: сер. {avg} ({count} оцінок)",
    gauge_subjects_avg: "Сер. з предм.",
    gauge_weighted_avg: "Зважений сер.",
    gauge_title_full: "Середній бал із середніх по предметах: {overall} | Зважений середній усіх оцінок: {all} (Натисніть для історії)",
    gauge_title_short: "Натисніть, щоб переглянути історію",
    delta_vs: "порівн. з {prev} ({count} оц.)",
    honors_yes: "★ Відмінник (≥4,75)",
    honors_to_go: "ще {diff} до 4,75",
    other_grades: "Інші ×{count}",
    gpa_history_title: "Історія середнього ({count} дн.)",
    sensor_link: "Сенсор ↗",
    close_btn: "Закрити ✕",
    trend_label: "Динаміка",
    trend_monthly: "Щомісяця",
    trend_weekly: "Щотижня",
    trend_gpa: "Нарост.",
    trend_gpa_title: "Наростаючий середній бал із предметів за семестр",
    compare_title: "Порівняння предметів ({count}) ▾",
    compare_best: "Найкращий: {name} ({avg})",
    compare_click_history: "{subject} (Натисніть для історії)",
    compare_track_title: "{subject}: {avg} ({count} оцінок)",
    pred_title: "Прогнозована семестрова/річна оцінка",
    pred_prefix: "прогн.",
    final_title: "Підсумкова оцінка",
    final_prefix: "підс.",
    pluses_title: "Плюси за активність",
    minuses_title: "Мінуси за активність",
    weight_prefix: "вага",
    avg_title: "Натисніть для історії середнього",
    avg_prefix: "сер.",
    open_calendar: "Відкрити календар →",
    no_lessons: "Немає найближчих уроків у вибраному вікні.",
    unknown: "Невідомо",
    lesson: "Урок",
    tag_canceled: "Скасовано",
    tag_added: "Додано",
    tag_replaced: "Замінено",
    tag_sub: "Заміна",
    tag_extra: "Додаткові",
    tag_all_day: "Весь день",
    tag_holiday: "Вихідний",
    tag_trip: "Екскурсія",
    tag_event: "Подія",
    room_prefix: "Каб.",
    replaces_prefix: "Замість:",
    also_prefix: "Також:",
    open_exams_calendar: "Відкрити календар контрольних →",
    sensor_details: "Деталі сенсора ↗",
    no_exams: "Немає найближчих контрольних у вибраному вікні.",
    exam: "Контрольна",
    hw_not_found: "Сутність домашніх завдань (To-Do) не знайдено.",
    open_todo: "Відкрити список завдань →",
    loading_hw: "Завантаження домашніх завдань…",
    error_hw: "Не вдалося завантажити завдання. Перевірте з'єднання та спробуйте ще раз.",
    retry_hw: "Повторити",
    highlights: "Підсумки",
    no_hw: "Немає домашніх завдань у вибраному вікні.",
    due_prefix: "Термін",
    hw_upcoming: "Майбутні",
    hw_completed: "Минулі / Виконані",
    no_messages: "Повідомлень немає.",
    translate_title: "Перекласти на {lang}",
    translate_btn: "Перекласти",
    copy_title: "Копіювати текст повідомлення",
    copy_btn: "Копіювати",
    copied_btn: "Скопійовано!",
    no_msg_content: "Текст повідомлення відсутній.",
    msg_new: "Нове",
    msg_withdrawn: "Відкликано",
    att_not_found: "Сутність відвідуваності не знайдено.",
    write_excuse: "Виправдати в eduVULCAN ↗",
    unjustified_title: "Невиправдані пропуски ({days} дн.)",
    absent: "Відсутній",
    no_unjustified: "Немає невиправданих пропусків за останні {days} дн.",
    today_topics_title: "Сьогоднішні уроки та теми",
    att_gauge_label: "Відвідуваність ({days} дн.)",
    att_present: "Присутн.",
    att_absent: "Пропуски",
    att_late: "Запізн.",
    att_justified: "Виправд.",
    att_today_label: "Сьогодні:",
    att_today_summary: "{present} прис. • {absent} проп. • {late} запізн. • {justified} випр.",
    details_link: "Деталі ↗",
    no_log: "Немає змін за останні 7 днів.",
    log_grade: "Оцінка",
    log_message: "Повідомлення",
    log_schedule: "Розклад",
    log_attendance: "Відвідуваність",
    log_exam: "Контрольна",
    log_homework: "Завдання",
    log_update: "Зміна",
    log_last_7d: "Останні 7 днів ({count})",
    ed_student: "Учень",
    ed_auto_student: "Автоматично перший учень",
    ed_person: "Особа (необов'язково, для локації)",
    ed_no_person: "Немає",
    ed_title: "Власний заголовок (необов'язково)",
    ed_title_ph: "Автоматично з імені учня",
    ed_color_canceled: "Розклад: Скасовано",
    ed_color_added: "Розклад: Додано",
    ed_color_sub: "Розклад: Заміна",
    ed_color_sprawdzian: "Контрольна / Тест",
    ed_color_kartkowka: "Самостійна / Опитування",
    ed_color_other: "Контрольна: Інше",
    ed_reset_colors: "Скинути кольори до типових",
  },
  ru: {
    tab_grades: "Оценки",
    tab_schedule: "Расписание",
    tab_exams: "Контрольные",
    tab_homework: "Домашние",
    tab_messages: "Сообщения",
    tab_attendance: "Посещаемость",
    tab_log: "Журнал",
    tab_info: "Инфо",
    briefing_home: "🏠 Дома",
    briefing_away: "📍 Вне дома",
    briefing_next: "Следующий: {lesson}",
    briefing_unread: "✉️ {count} непрочит.",
    briefing_hw_due: "📝 {count} дом. зад.",
    briefing_latest_grade: "⭐ Последняя: {grade}",
    tablist_aria: "Разделы eduVULCAN",
    kpi_latest_grade: "Последняя оценка",
    kpi_grades: "Оценки",
    kpi_next_lesson: "Следующий урок",
    kpi_unread: "Непрочитанные",
    lucky_header: "Счастливый №{num}",
    lucky_banner: "🍀 Сегодня ТВОЙ Счастливый Номер (№{num})!",
    milestone_term: "⏳ Семестр {num}: {pct}% (осталось {days} дн.)",
    milestone_att_streak: "🔥 {days} дн. полной посещаемости",
    milestone_grade_streak: "🌟 {count}× ≥5 подряд",
    milestone_hw_done: "✅ Все домашние выполнены!",
    milestone_hw_due: "📝 {count} дом. зад.",
    milestone_next_7d: "📅 Ближайшие 7 дн.: {parts}",
    milestone_exams_count: "{count} контр.{s}",
    milestone_changes_count: "{count} изм. в расписании",
    no_grades: "Оценок пока нет.",
    no_dated_grades: "Числовых оценок с датой пока нет.",
    no_trend_grades: "Нет числовых оценок с датой для графика.",
    gpa_history_aria: "История среднего балла по предметам",
    gpa_history_tooltip: "{date}: {avg} ({count} оценок)",
    trend_chart_aria: "График динамики оценок",
    trend_bar_title: "{period}: ср. {avg} ({count} оценок)",
    gauge_subjects_avg: "Ср. по предм.",
    gauge_weighted_avg: "Взвешенный ср.",
    gauge_title_full: "Средний балл по предметам: {overall} | Взвешенный средний всех оценок: {all} (Нажмите для истории)",
    gauge_title_short: "Нажмите для просмотра истории",
    delta_vs: "к {prev} ({count} оц.)",
    honors_yes: "★ Отличник (≥4,75)",
    honors_to_go: "ещё {diff} до 4,75",
    other_grades: "Другие ×{count}",
    gpa_history_title: "История среднего ({count} дн.)",
    sensor_link: "Сенсор ↗",
    close_btn: "Закрыть ✕",
    trend_label: "Динамика",
    trend_monthly: "По месяцам",
    trend_weekly: "По неделям",
    trend_gpa: "Нараст.",
    trend_gpa_title: "Нарастающий средний балл по предметам за семестр",
    compare_title: "Сравнение предметов ({count}) ▾",
    compare_best: "Лучший: {name} ({avg})",
    compare_click_history: "{subject} (Нажмите для истории)",
    compare_track_title: "{subject}: {avg} ({count} оценок)",
    pred_title: "Предполагаемая семестровая/годовая оценка",
    pred_prefix: "предп.",
    final_title: "Итоговая оценка",
    final_prefix: "итог.",
    pluses_title: "Плюсы за активность",
    minuses_title: "Минусы за активность",
    weight_prefix: "вес",
    avg_title: "Нажмите для истории среднего",
    avg_prefix: "ср.",
    open_calendar: "Открыть календарь →",
    no_lessons: "Нет ближайших уроков в выбранном окне.",
    unknown: "Неизвестно",
    lesson: "Урок",
    tag_canceled: "Отменено",
    tag_added: "Добавлено",
    tag_replaced: "Заменено",
    tag_sub: "Замена",
    tag_extra: "Дополнительные",
    tag_all_day: "Весь день",
    tag_holiday: "Выходной",
    tag_trip: "Экскурсия",
    tag_event: "Событие",
    room_prefix: "Каб.",
    replaces_prefix: "Вместо:",
    also_prefix: "Также:",
    open_exams_calendar: "Открыть календарь контрольных →",
    sensor_details: "Детали сенсора ↗",
    no_exams: "Нет ближайших контрольных в выбранном окне.",
    exam: "Контрольная",
    hw_not_found: "Сущность домашних заданий (To-Do) не найдена.",
    open_todo: "Открыть список задач →",
    loading_hw: "Загрузка домашних заданий…",
    error_hw: "Не удалось загрузить задания. Проверьте соединение и попробуйте снова.",
    retry_hw: "Повторить",
    highlights: "Сводка",
    no_hw: "Нет домашних заданий в выбранном окне.",
    due_prefix: "Срок",
    hw_upcoming: "Предстоящие",
    hw_completed: "Прошедшие / Выполненные",
    no_messages: "Сообщений нет.",
    translate_title: "Перевести на {lang}",
    translate_btn: "Перевести",
    copy_title: "Копировать текст сообщения",
    copy_btn: "Копировать",
    copied_btn: "Скопировано!",
    no_msg_content: "Текст сообщения отсутствует.",
    msg_new: "Новое",
    msg_withdrawn: "Отозвано",
    att_not_found: "Сущность посещаемости не найдена.",
    write_excuse: "Оправдать в eduVULCAN ↗",
    unjustified_title: "Неуважительные пропуски ({days} дн.)",
    absent: "Отсутствует",
    no_unjustified: "Нет неуважительных пропусков за последние {days} дн.",
    today_topics_title: "Сегодняшние уроки и темы",
    att_gauge_label: "Посещаемость ({days} дн.)",
    att_present: "Присут.",
    att_absent: "Пропуски",
    att_late: "Опозд.",
    att_justified: "Уважит.",
    att_today_label: "Сегодня:",
    att_today_summary: "{present} прис. • {absent} проп. • {late} опозд. • {justified} уваж.",
    details_link: "Детали ↗",
    no_log: "Нет изменений за последние 7 дней.",
    log_grade: "Оценка",
    log_message: "Сообщение",
    log_schedule: "Расписание",
    log_attendance: "Посещаемость",
    log_exam: "Контрольная",
    log_homework: "Задание",
    log_update: "Изменение",
    log_last_7d: "Последние 7 дней ({count})",
    ed_student: "Ученик",
    ed_auto_student: "Автоматически первый ученик",
    ed_person: "Человек (необязательно, для локации)",
    ed_no_person: "Нет",
    ed_title: "Свой заголовок (необязательно)",
    ed_title_ph: "Автоматически из имени ученика",
    ed_color_canceled: "Расписание: Отменено",
    ed_color_added: "Расписание: Добавлено",
    ed_color_sub: "Расписание: Замена",
    ed_color_sprawdzian: "Контрольная / Тест",
    ed_color_kartkowka: "Самостоятельная / Опрос",
    ed_color_other: "Контрольная: Другое",
    ed_reset_colors: "Сбросить цвета по умолчанию",
  },
};

function t(lang, key, vars = {}) {
  const dict = STRINGS[lang] || STRINGS.en;
  let str = dict[key] ?? STRINGS.en[key] ?? key;
  for (const [k, v] of Object.entries(vars)) {
    str = str.replaceAll(`{${k}}`, String(v ?? ""));
  }
  return str;
}

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const MONTH_ABBR = {
  en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
  pl: ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"],
  uk: ["січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру"],
  ru: ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"],
};

function formatPeriodLabel(period, lang = "en") {
  const s = String(period || "");
  const mMonth = s.match(/^\d{4}-(\d{2})$/);
  if (mMonth) {
    const idx = Number(mMonth[1]) - 1;
    const months = MONTH_ABBR[lang] || MONTH_ABBR.en;
    if (idx >= 0 && idx < 12) return months[idx];
  }
  return s.length > 5 ? s.slice(5) : s;
}

function formatShortDate(isoStr, lang = "en") {
  if (!isoStr || isoStr.length < 10) return "";
  const [y, m, d] = isoStr.slice(0, 10).split("-");
  if (!y || !m || !d) return isoStr.slice(0, 10);
  const idx = Number(m) - 1;
  const months = MONTH_ABBR[lang] || MONTH_ABBR.en;
  const mon = idx >= 0 && idx < 12 ? months[idx] : m;
  return `${d} ${mon} ${y.slice(2)}`;
}

function slugifySubject(name) {
  return String(name || "other")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/ł/g, "l")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || "other";
}

function htmlToPlainText(rawHtml) {
  return String(rawHtml || "")
    .replace(/<\s*br\s*\/?>/gi, "\n")
    .replace(/<\/\s*(p|div|li|tr|h[1-6])\s*>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/gi, " ")
    .replace(/&amp;/gi, "&")
    .replace(/&lt;/gi, "<")
    .replace(/&gt;/gi, ">")
    .replace(/&quot;/gi, '"')
    .replace(/&#39;/gi, "'")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function htmlToSafeParagraphs(rawHtml) {
  const text = htmlToPlainText(rawHtml);
  return text
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p) => `<p class="msg-para">${esc(p).replaceAll("\n", "<br>")}</p>`)
    .join("");
}

function gradeColor(value, content) {
  let v = value;
  if (v === null || v === undefined) {
    const s = String(content || "").trim();
    if (/^[1-6]\s*[+-]?$/.test(s)) {
      v = Number(s[0]);
    }
  }
  if (v === null || v === undefined || Number.isNaN(Number(v))) {
    return "var(--ev-accent)";
  }
  const n = Number(v);
  if (n >= 5.75) return "#0d9488";
  if (n >= 4.75) return "#2e7d32";
  if (n >= 3.75) return "var(--ev-accent)";
  if (n >= 2.75) return "#d97706";
  return "#c62828";
}

function renderCumulativeLineSvg(pts, lang = "en") {
  if (!pts || !pts.length) {
    return `<p class="meta">${esc(t(lang, "no_dated_grades"))}</p>`;
  }
  const w = 520;
  const h = 110;
  const padX = 24;
  const padTop = 14;
  const padBot = 20;
  const plotW = w - padX * 2;
  const plotH = h - padTop - padBot;
  const yFor = (val) => {
    const clamped = Math.max(1, Math.min(6, Number(val)));
    return padTop + ((6 - clamped) / 5) * plotH;
  };
  const coords = pts.map((p, i) => {
    const x = pts.length === 1 ? w / 2 : padX + (i / (pts.length - 1)) * plotW;
    const y = yFor(p.average);
    return { x, y, avg: p.average, date: p.date, count: p.count };
  });
  const linePts = coords.map((c) => `${c.x.toFixed(1)},${c.y.toFixed(1)}`).join(" ");
  const areaPts =
    coords.length > 1
      ? `${coords[0].x.toFixed(1)},${(padTop + plotH).toFixed(1)} ${linePts} ${coords[coords.length - 1].x.toFixed(1)},${(padTop + plotH).toFixed(1)}`
      : "";
  const firstLbl = formatShortDate(pts[0].date, lang);
  const lastLbl = formatShortDate(pts[pts.length - 1].date, lang);
  return `
    <svg viewBox="0 0 ${w} ${h}" class="gpa-history-svg" role="img" aria-label="${esc(t(lang, "gpa_history_aria"))}">
      <line x1="${padX}" y1="${yFor(4.75).toFixed(1)}" x2="${w - padX}" y2="${yFor(4.75).toFixed(1)}" stroke="#2e7d32" stroke-width="1" stroke-dasharray="3 3" opacity="0.55" />
      <text x="${w - padX}" y="${(yFor(4.75) - 3).toFixed(1)}" text-anchor="end" class="gpa-lbl">4.75</text>
      ${areaPts ? `<polygon points="${areaPts}" fill="var(--ev-accent)" opacity="0.16" />` : ""}
      ${coords.length > 1 ? `<polyline points="${linePts}" fill="none" stroke="var(--ev-accent)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />` : ""}
      ${coords
        .map(
          (c) => `
        <g>
          <title>${esc(t(lang, "gpa_history_tooltip", { date: formatShortDate(c.date, lang), avg: c.avg, count: c.count }))}</title>
          <circle cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="3.2" fill="${esc(gradeColor(c.avg, ""))}" stroke="var(--card-background-color, #1c1c1c)" stroke-width="1.1" />
        </g>`
        )
        .join("")}
      <text x="${padX}" y="${h - 4}" text-anchor="start" class="gpa-lbl">${esc(firstLbl)} (${esc(pts[0].average)})</text>
      ${pts.length > 1 ? `<text x="${w - padX}" y="${h - 4}" text-anchor="end" class="gpa-lbl">${esc(lastLbl)} (${esc(pts[pts.length - 1].average)})</text>` : ""}
    </svg>`;
}

function renderTrendChartSvg(series, lang = "en") {
  const pts = (series || []).filter(
    (p) => p.average !== null && p.average !== undefined
  );
  if (!pts.length) {
    return `<p class="meta">${esc(t(lang, "no_trend_grades"))}</p>`;
  }
  return `
    <div class="trend-bars-wrap" role="img" aria-label="${esc(t(lang, "trend_chart_aria"))}">
      <div class="trend-bars">
        ${pts
          .map((p) => {
            const clamped = Math.max(1, Math.min(6, Number(p.average)));
            const hPct = Math.max(12, ((clamped - 1) / 5) * 100);
            const shortLbl = formatPeriodLabel(p.period, lang);
            const color = gradeColor(p.average, "");
            return `
              <div class="tbar-col" title="${esc(t(lang, "trend_bar_title", { period: p.period, avg: p.average, count: p.count }))}">
                <span class="tbar-val">${esc(p.average)}</span>
                <div class="tbar-track">
                  <div class="tbar-fill" style="height:${hPct.toFixed(1)}%;background:${esc(color)}"></div>
                </div>
                <span class="tbar-lbl">${esc(shortLbl)}</span>
              </div>`;
          })
          .join("")}
      </div>
    </div>`;
}

function renderGaugeSvg(value, min, max, label, unit, color) {
  const clamped = Math.max(min, Math.min(max, Number(value) || min));
  const pct = max > min ? (clamped - min) / (max - min) : 0;
  const r = 36;
  const circ = Math.PI * r;
  const dash = (pct * circ).toFixed(1);
  const display = value !== null && value !== undefined ? `${value}${unit}` : "—";
  return `
    <div class="gauge-wrap">
      <svg viewBox="0 0 100 58" class="gauge-svg" aria-label="${esc(label)}: ${esc(display)}">
        <path d="M 14 50 A 36 36 0 0 1 86 50" fill="none" stroke="var(--ev-border)" stroke-width="8" stroke-linecap="round" />
        <path d="M 14 50 A 36 36 0 0 1 86 50" fill="none" stroke="${esc(color)}" stroke-width="8" stroke-linecap="round"
              stroke-dasharray="${dash} ${circ.toFixed(1)}" />
        <text x="50" y="46" text-anchor="middle" class="gauge-val">${esc(display)}</text>
      </svg>
      <span class="gauge-lbl">${esc(label)}</span>
    </div>`;
}

function resolveEntities(hass, config) {
  const states = hass?.states || {};
  const studentInfoAnchor = config.student_info_entity || "";
  let gradesEntity = config.grades_entity || config.entity || "";

  let prefix = "";
  if (studentInfoAnchor.startsWith("sensor.") && studentInfoAnchor.endsWith("_student_info")) {
    prefix = studentInfoAnchor.slice("sensor.".length, -"_student_info".length);
  } else if (gradesEntity.startsWith("sensor.") && gradesEntity.endsWith("_grades_count")) {
    prefix = gradesEntity.slice("sensor.".length, -"_grades_count".length);
  } else if (!gradesEntity) {
    gradesEntity =
      Object.keys(states).find(
        (id) => id.startsWith("sensor.") && id.endsWith("_grades_count") && states[id]?.attributes?.by_subject !== undefined
      ) || "";
    if (gradesEntity.startsWith("sensor.") && gradesEntity.endsWith("_grades_count")) {
      prefix = gradesEntity.slice("sensor.".length, -"_grades_count".length);
    }
  }

  const pick = (explicit, fallback) => explicit || (fallback && states[fallback] ? fallback : "");

  return {
    grades: pick(gradesEntity, prefix ? `sensor.${prefix}_grades_count` : ""),
    latestGrade: pick(config.latest_grade_entity, prefix ? `sensor.${prefix}_latest_grade` : ""),
    subjectsAverage: pick(config.subjects_average_entity, prefix ? `sensor.${prefix}_subjects_average` : ""),
    nextLesson: pick(config.next_lesson_entity, prefix ? `sensor.${prefix}_next_lesson` : ""),
    unreadMessages: pick(config.unread_messages_entity, prefix ? `sensor.${prefix}_unread_messages` : ""),
    attendance: pick(config.attendance_entity, prefix ? `sensor.${prefix}_attendance_today` : ""),
    luckyNumber: pick(config.lucky_number_entity, prefix ? `sensor.${prefix}_lucky_number` : ""),
    studentInfo: pick(config.student_info_entity, prefix ? `sensor.${prefix}_student_info` : ""),
    upcomingExams: pick(config.upcoming_exams_entity, prefix ? `sensor.${prefix}_upcoming_exams` : ""),
    homework: pick(config.homework_entity, prefix ? `todo.${prefix}_homework` : ""),
    person: config.person_entity || "",
    prefix,
  };
}

class EduVulcanCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
    this._activeTab = "grades";
    this._gradeTrendMode = "monthly";
    this._showGpaHistory = false;
    this._expandedMsgId = null;
    this._todoItems = null;
    this._todoEntityId = "";
    this._todoSignature = "";
    this._todoRequest = 0;
    this._todoError = false;
    this._lastStateSignature = "";
    this._openDetailsByTab = new Map();
    this._renderedTab = null;
  }

  static getConfigElement() {
    return document.createElement(EDITOR_TAG);
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    this._lastStateSignature = "";
    this._syncTodoItems();
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const entities = resolveEntities(hass, this._config);
    const sig = [hass.language, hass.locale?.language, ...Object.values(entities)
      .filter(Boolean)
      .map((id) => {
        const st = hass.states[id];
        return st ? `${id}:${st.state}:${st.last_updated}` : id;
      })
    ].join("|");

    if (sig !== this._lastStateSignature) {
      this._lastStateSignature = sig;
      this._syncTodoItems();
      this._render();
    }
  }

  _syncTodoItems() {
    if (!this._hass) return;
    const entityId = resolveEntities(this._hass, this._config).homework;
    if (entityId !== this._todoEntityId) {
      this._todoEntityId = entityId;
      this._todoItems = null;
      this._todoError = false;
      this._todoSignature = "";
      this._todoRequest++;
    }
    const state = entityId && this._hass.states[entityId];
    if (!state) {
      if (this._todoSignature) this._todoRequest++;
      this._todoSignature = "";
      this._todoItems = null;
      this._todoError = false;
      return;
    }
    const signature = `${state.state}:${state.last_updated}`;
    if (signature !== this._todoSignature) {
      this._todoSignature = signature;
      this._fetchTodoItems(entityId);
    }
  }

  async _fetchTodoItems(entityId) {
    const request = ++this._todoRequest;
    try {
      const res = await this._hass.callWS({
        type: "todo/item/list",
        entity_id: entityId,
      });
      if (request !== this._todoRequest || entityId !== this._todoEntityId) return;
      if (!Array.isArray(res?.items)) throw new Error("Invalid to-do response");
      this._todoItems = res.items;
      this._todoError = false;
      this._render();
    } catch {
      if (request !== this._todoRequest || entityId !== this._todoEntityId) return;
      console.error("eduVULCAN: unable to load homework");
      this._todoItems = null;
      this._todoError = true;
      this._todoSignature = "";
      this._render();
    }
  }

  getCardSize() {
    return 6;
  }

  _openMoreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent("hass-more-info", {
        detail: { entityId },
        bubbles: true,
        composed: true,
      })
    );
  }

  _navigate(path) {
    if (!path) return;
    window.history.pushState(null, "", path);
    window.dispatchEvent(
      new CustomEvent("location-changed", {
        detail: { replace: false },
        bubbles: true,
        composed: true,
      })
    );
  }

  _selectTab(tabId, focusTab = false) {
    this._activeTab = tabId;
    this._render();
    if (focusTab) {
      const btn = this.shadowRoot?.querySelector(`[role="tab"][data-tab="${tabId}"]`);
      if (btn) {
        btn.focus();
        btn.scrollIntoView({ block: "nearest", inline: "nearest" });
      }
    }
  }

  _onTabKeyDown(event) {
    const idx = TAB_IDS.indexOf(this._activeTab);
    if (idx === -1) return;
    let nextIdx = idx;
    if (event.key === "ArrowRight") nextIdx = (idx + 1) % TAB_IDS.length;
    else if (event.key === "ArrowLeft") nextIdx = (idx - 1 + TAB_IDS.length) % TAB_IDS.length;
    else if (event.key === "Home") nextIdx = 0;
    else if (event.key === "End") nextIdx = TAB_IDS.length - 1;
    else return;

    event.preventDefault();
    this._selectTab(TAB_IDS[nextIdx], true);
  }

  _renderGradesPanel(gradesState, entities, lang) {
    const bySubject = gradesState?.attributes?.by_subject || {};
    const analytics = gradesState?.attributes?.analytics || {};
    const subjects = Object.keys(bySubject);
    if (!subjects.length) {
      return `<p class="empty">${esc(t(lang, "no_grades"))}</p>`;
    }

    const overall = analytics.overall_subject_average ?? analytics.overall_average;
    const allGradesAvg = analytics.overall_average;
    const gaugeLabel =
      analytics.overall_subject_average !== undefined && analytics.overall_subject_average !== null
        ? t(lang, "gauge_subjects_avg")
        : t(lang, "gauge_weighted_avg");
    const gaugeColor =
      overall >= 4.75 ? "#2e7d32" : overall >= 3.5 ? "var(--ev-accent)" : "#d97706";
    const series =
      this._gradeTrendMode === "weekly"
        ? analytics.weekly || []
        : this._gradeTrendMode === "gpa"
          ? analytics.cumulative_monthly || []
          : analytics.monthly || [];

    const nonEmptyPts = series.filter((p) => p.average !== null && p.average !== undefined);
    const prevPt = nonEmptyPts.length >= 2 ? nonEmptyPts[nonEmptyPts.length - 2] : null;
    const curPt = nonEmptyPts.length >= 2 ? nonEmptyPts[nonEmptyPts.length - 1] : null;
    const delta =
      prevPt && curPt ? Number((curPt.average - prevPt.average).toFixed(2)) : null;
    const prevLbl = prevPt ? formatPeriodLabel(prevPt.period, lang) : "";
    const deltaHtml =
      delta !== null
        ? `<span class="delta-pill ${delta >= 0 ? "up" : "down"}">${delta >= 0 ? "↑ +" : "↓ "}${esc(delta)} ${esc(t(lang, "delta_vs", { prev: prevLbl, count: curPt.count }))}</span>`
        : "";

    const honorsHtml =
      overall !== undefined && overall !== null
        ? overall >= 4.75
          ? `<span class="insight-pill good">${esc(t(lang, "honors_yes"))}</span>`
          : `<span class="insight-pill">${esc(t(lang, "honors_to_go", { diff: (4.75 - overall).toFixed(2) }))}</span>`
        : "";

    const bestSubj = analytics.best_subject;
    const needsAttn = (analytics.needs_attention || []).slice(0, 3);
    const dist = analytics.distribution || {};
    const distEntries = Object.entries(dist).sort((a, b) => Number(b[0]) - Number(a[0]));
    const distHtml = distEntries.length
      ? `
        <div class="dist-row">
          ${distEntries
            .map(
              ([gradeVal, cnt]) =>
                `<span class="dist-pill" style="border-color:${esc(gradeColor(gradeVal, gradeVal))}"><strong style="color:${esc(gradeColor(gradeVal, gradeVal))}">${esc(gradeVal)}</strong> ×${esc(cnt)}</span>`
            )
            .join("")}
          ${analytics.descriptive_count ? `<span class="dist-pill">${esc(t(lang, "other_grades", { count: analytics.descriptive_count }))}</span>` : ""}
        </div>`
      : "";

    const insightsHtml =
      honorsHtml || bestSubj || needsAttn.length
        ? `
          <div class="insights-row">
            ${honorsHtml}
            ${bestSubj ? `<span class="insight-pill good">🏆 ${esc(bestSubj.name)} (${esc(bestSubj.average)})</span>` : ""}
            ${needsAttn.length ? `<span class="insight-pill warn">⚠ ${needsAttn.map((n) => `${esc(n.name)} (${esc(n.average)})`).join(", ")}</span>` : ""}
          </div>`
        : "";

    const cumHistory = analytics.cumulative_history || [];
    const gpaHistoryHtml =
      this._showGpaHistory && cumHistory.length
        ? `
          <div class="compare-card gpa-history-card">
            <div class="subject-head">
              <h3 class="subject-title">${esc(t(lang, "gpa_history_title", { count: cumHistory.length }))}</h3>
              <div class="header-meta">
                ${entities.subjectsAverage ? `<button type="button" class="link-title" data-more-info="${esc(entities.subjectsAverage)}">${esc(t(lang, "sensor_link"))}</button>` : ""}
                <button type="button" class="link-title" data-toggle-gpa-history="1">${esc(t(lang, "close_btn"))}</button>
              </div>
            </div>
            ${renderCumulativeLineSvg(cumHistory, lang)}
          </div>`
        : "";

    const gaugeBtnTitle =
      allGradesAvg !== undefined && allGradesAvg !== null
        ? t(lang, "gauge_title_full", { overall, all: allGradesAvg })
        : t(lang, "gauge_title_short");

    const analyticsHtml =
      overall !== undefined && overall !== null
        ? `
          <div class="analytics-card">
            <button type="button" class="gauge-btn" data-toggle-gpa-history="1" title="${esc(gaugeBtnTitle)}">
              ${renderGaugeSvg(overall, 1, 6, gaugeLabel, "", gaugeColor)}
            </button>
            <div class="trend-box">
              <div class="trend-head">
                <span class="meta">${esc(t(lang, "trend_label"))} ${deltaHtml}</span>
                <div class="seg-btns">
                  <button type="button" class="seg-btn ${this._gradeTrendMode === "monthly" ? "active" : ""}" data-trend="monthly">${esc(t(lang, "trend_monthly"))}</button>
                  <button type="button" class="seg-btn ${this._gradeTrendMode === "weekly" ? "active" : ""}" data-trend="weekly">${esc(t(lang, "trend_weekly"))}</button>
                  <button type="button" class="seg-btn ${this._gradeTrendMode === "gpa" ? "active" : ""}" data-trend="gpa" title="${esc(t(lang, "trend_gpa_title"))}">${esc(t(lang, "trend_gpa"))}</button>
                </div>
              </div>
              ${renderTrendChartSvg(series, lang)}
            </div>
            <div class="summary-side">
              ${distHtml}
              ${insightsHtml}
            </div>
          </div>
          ${gpaHistoryHtml}`
        : "";

    const subjectAvgs = analytics.subject_averages || {};
    const subjectPluses = analytics.subject_pluses || {};
    const subjectMinuses = analytics.subject_minuses || {};
    const officialAvgs = analytics.official_averages || {};
    const summaryBySubject = gradesState?.attributes?.summary_by_subject || {};
    const states = this._hass?.states || {};

    const comparisonRows = subjects
      .map((subject) => {
        const avg = officialAvgs[subject] ?? subjectAvgs[subject];
        return {
          subject,
          avg: avg !== undefined && avg !== null ? Number(avg) : null,
          count: (bySubject[subject] || []).length,
        };
      })
      .filter((r) => r.avg !== null && !Number.isNaN(r.avg))
      .sort((a, b) => b.avg - a.avg || a.subject.localeCompare(b.subject));

    const comparisonHtml = comparisonRows.length
      ? `
        <details class="compare-card" data-persist="comparison">
          <summary class="subject-head compare-summary subject-summary">
            <h3 class="subject-title">${esc(t(lang, "compare_title", { count: comparisonRows.length }))}</h3>
            <span class="meta">${bestSubj ? esc(t(lang, "compare_best", { name: bestSubj.name, avg: bestSubj.average })) : "1.0 – 6.0"}</span>
          </summary>
          <div class="compare-list">
            ${comparisonRows
              .map((r) => {
                const pct = Math.max(4, Math.min(100, ((r.avg - 1) / 5) * 100));
                const color = gradeColor(r.avg, "");
                const slug = slugifySubject(r.subject);
                const avgEntity = entities.prefix ? `sensor.${entities.prefix}_avg_${slug}` : "";
                const subjEntity = entities.prefix ? `sensor.${entities.prefix}_grades_${slug}` : "";
                const targetEntity = (avgEntity && states[avgEntity]) ? avgEntity : (subjEntity && states[subjEntity] ? subjEntity : "");
                const lblHtml = targetEntity
                  ? `<button type="button" class="compare-name link-title" data-more-info="${esc(targetEntity)}" title="${esc(t(lang, "compare_click_history", { subject: r.subject }))}">${esc(r.subject)}</button>`
                  : `<span class="compare-name" title="${esc(r.subject)}">${esc(r.subject)}</span>`;
                return `
                  <div class="compare-row">
                    ${lblHtml}
                    <div class="compare-track" title="${esc(t(lang, "compare_track_title", { subject: r.subject, avg: r.avg, count: r.count }))}">
                      <div class="compare-target" aria-hidden="true"></div>
                      <div class="compare-fill" style="width:${pct.toFixed(1)}%;background:${esc(color)}"></div>
                    </div>
                    <span class="compare-val">${esc(r.avg.toFixed(2))} <span class="meta">(${esc(r.count)})</span></span>
                  </div>`;
              })
              .join("")}
          </div>
        </details>`
      : "";

    const subjectsHtml = subjects
      .map((subject) => {
        const items = bySubject[subject] || [];
        const subjAvg = officialAvgs[subject] ?? subjectAvgs[subject];
        const pluses = subjectPluses[subject] || 0;
        const minuses = subjectMinuses[subject] || 0;
        const summary = summaryBySubject[subject] || {};
        const summaryTags = [
          pluses ? `<span class="avg-pill" title="${esc(t(lang, "pluses_title"))}">+${esc(pluses)}</span>` : "",
          minuses ? `<span class="avg-pill" title="${esc(t(lang, "minuses_title"))}">-${esc(minuses)}</span>` : "",
          summary.predicted ? `<span class="avg-pill" title="${esc(t(lang, "pred_title"))}">${esc(t(lang, "pred_prefix"))} ${esc(summary.predicted)}</span>` : "",
          summary.final ? `<span class="avg-pill" title="${esc(t(lang, "final_title"))}">${esc(t(lang, "final_prefix"))} ${esc(summary.final)}</span>` : "",
        ].filter(Boolean).join("");
        const slug = slugifySubject(subject);
        const subjEntity = entities.prefix ? `sensor.${entities.prefix}_grades_${slug}` : "";
        const avgEntity = entities.prefix ? `sensor.${entities.prefix}_avg_${slug}` : "";
        const hasSubjEntity = subjEntity && Boolean(states[subjEntity]);
        const hasAvgEntity = avgEntity && Boolean(states[avgEntity]);

        const chips = items
          .map((g) => {
            const comment = g.comment ? ` — ${esc(g.comment)}` : "";
            const title = [g.column, g.category, g.weight ? `${t(lang, "weight_prefix")} ${g.weight}` : "", g.teacher, g.comment]
              .filter(Boolean)
              .join(" • ");
            return `
              <li class="grade-row" title="${esc(title)}">
                <span class="badge" style="background:${esc(gradeColor(g.value, g.content))}">${esc(g.content)}</span>
                <span class="meta">${esc(formatShortDate(g.created_at, lang) || g.date)}${comment}</span>
              </li>`;
          })
          .join("");

        const titleHtml = hasSubjEntity
          ? `<button type="button" class="link-title" data-more-info="${esc(subjEntity)}">${esc(subject)} ↗</button>`
          : `<span>${esc(subject)}</span>`;

        const avgPillHtml = subjAvg !== undefined
          ? hasAvgEntity
            ? `<button type="button" class="avg-pill avg-btn" data-more-info="${esc(avgEntity)}" title="${esc(t(lang, "avg_title"))}">${esc(t(lang, "avg_prefix"))} ${esc(subjAvg)}</button>`
            : `<span class="avg-pill">${esc(t(lang, "avg_prefix"))} ${esc(subjAvg)}</span>`
          : "";

        return `
          <details class="subject-group" data-persist="subject:${esc(subject)}">
            <summary class="subject-head compare-summary">
              <span class="subject-title">${esc(subject)}</span>
              <span class="meta">${esc(items.length)} ${esc(t(lang, "kpi_grades"))}</span>
            </summary>
            <div class="subject-head">
              <h3 class="subject-title">${titleHtml}</h3>
              <div class="header-meta">
                ${summaryTags}
                ${avgPillHtml}
              </div>
            </div>
            <ul class="list">${chips}</ul>
          </details>`;
      })
      .join("");

    return analyticsHtml + comparisonHtml + subjectsHtml;
  }

  _renderSchedulePanel(nextLessonState, lang) {
    const lessons = nextLessonState?.attributes?.lessons || [];
    const headerLink = `<div class="panel-actions"><button type="button" class="action-link" data-nav="/calendar">${esc(t(lang, "open_calendar"))}</button></div>`;
    if (!lessons.length) {
      return `${headerLink}<p class="empty">${esc(t(lang, "no_lessons"))}</p>`;
    }

    const byDate = new Map();
    for (const l of lessons) {
      const day = l.date || t(lang, "unknown");
      if (!byDate.has(day)) byDate.set(day, []);
      byDate.get(day).push(l);
    }

    const groups = Array.from(byDate.entries())
      .map(([day, dayLessons]) => {
        const allDayLessons = dayLessons.filter(
          (l) => l.is_all_day || (!l.start_time && !l.end_time)
        );
        const timedLessons = dayLessons.filter(
          (l) => !l.is_all_day && (l.start_time || l.end_time)
        );

        const allDayRows = allDayLessons
          .map((ev) => {
            const kind = ev.event_kind || "";
            const kindTag =
              kind === "vacation"
                ? `<span class="tag tag-info">${esc(t(lang, "tag_holiday"))}</span>`
                : kind === "trip"
                  ? `<span class="tag tag-info">${esc(t(lang, "tag_trip"))}</span>`
                  : ev.is_extra
                    ? `<span class="tag tag-extra">${esc(t(lang, "tag_extra"))}</span>`
                    : `<span class="tag tag-info">${esc(t(lang, "tag_event"))}</span>`;
            const evDetail = ev.event && ev.event !== ev.subject ? ev.event : "";
            const metaParts = [ev.teacher, evDetail, ev.change_reason, ev.change_note]
              .filter((p) => p && p !== ev.subject)
              .map(esc);
            return `
              <li class="row all-day">
                <span class="time">${esc(t(lang, "tag_all_day"))}</span>
                <div class="row-main">
                  <span class="row-title"><span class="subject-text">${esc(ev.subject || ev.event || t(lang, "tag_event"))}</span> ${kindTag}</span>
                  ${metaParts.length ? `<span class="meta">${metaParts.join(" • ")}</span>` : ""}
                </div>
              </li>`;
          })
          .join("");

        const bySlot = new Map();
        for (const l of timedLessons) {
          const slotKey = `${l.start_time || ""}|${l.end_time || ""}`;
          if (!bySlot.has(slotKey)) bySlot.set(slotKey, []);
          bySlot.get(slotKey).push(l);
        }

        const rows = Array.from(bySlot.values())
          .map((slotLessons) => {
            const active = slotLessons.filter((x) => !x.is_canceled);
            const canceled = slotLessons.filter((x) => x.is_canceled);
            const primary =
              active.find((x) => x.is_class_absence || x.is_added || x.is_substitution) ||
              active[0] ||
              canceled[0];

            const badge = primary.is_canceled
              ? `<span class="tag tag-danger">${esc(t(lang, "tag_canceled"))}</span>`
              : primary.is_added
                ? `<span class="tag tag-success">${esc(t(lang, "tag_added"))}</span>`
                : primary.is_class_absence
                  ? `<span class="tag tag-warn">${esc(t(lang, "tag_replaced"))}</span>`
                  : primary.is_substitution
                    ? `<span class="tag tag-warn">${esc(t(lang, "tag_sub"))}</span>`
                    : primary.is_extra
                      ? `<span class="tag tag-extra">${esc(t(lang, "tag_extra"))}</span>`
                      : primary.event_kind === "trip"
                        ? `<span class="tag tag-info">${esc(t(lang, "tag_trip"))}</span>`
                        : "";
            const extraBadge =
              primary.is_extra &&
              (primary.is_canceled || primary.is_added || primary.is_class_absence || primary.is_substitution)
                ? ` <span class="tag tag-extra">${esc(t(lang, "tag_extra"))}</span>`
                : "";
            const rowCls = primary.is_canceled
              ? "canceled"
              : primary.is_added
                ? "added"
                : primary.is_class_absence || primary.is_substitution
                  ? "sub"
                  : primary.is_extra
                    ? "extra"
                    : "";

            const roomPrefix = t(lang, "room_prefix");
            const roomTag = primary.room
              ? `<span class="tag tag-room" title="${esc(roomPrefix)} ${esc(primary.room)}">${esc(primary.room)}</span>`
              : "";
            const rawChangeInfo = primary.change_reason || primary.change_note || "";
            const changeInfo = rawChangeInfo !== primary.subject ? rawChangeInfo : "";
            const eventInfo = primary.event && primary.event !== primary.subject ? primary.event : "";
            const origSelfParts = [
              primary.original_subject,
              primary.original_room ? `${roomPrefix} ${primary.original_room}` : "",
              primary.original_teacher,
            ]
              .filter(Boolean)
              .map(esc);
            const replacedItems = [];
            if (origSelfParts.length) {
              replacedItems.push(`<span class="strike">${origSelfParts.join(" • ")}</span>`);
            }
            if (!primary.is_canceled && canceled.length) {
              for (const c of canceled) {
                const cParts = [c.subject, c.room ? `${roomPrefix} ${c.room}` : "", c.teacher]
                  .filter(Boolean)
                  .map(esc);
                if (cParts.length) {
                  replacedItems.push(`<span class="strike">${cParts.join(" • ")}</span>`);
                }
              }
            }
            const replacedHtml = replacedItems.length
              ? `${esc(t(lang, "replaces_prefix"))} ${replacedItems.join(", ")}`
              : "";
            const extraActive = active
              .filter((x) => x !== primary)
              .map((x) => esc(x.subject))
              .join(", ");

            const metaParts = [
              primary.teacher,
              primary.group,
              eventInfo,
              changeInfo,
            ]
              .filter(Boolean)
              .map(esc);
            if (extraActive) metaParts.push(`${esc(t(lang, "also_prefix"))} ${extraActive}`);
            if (replacedHtml) metaParts.push(replacedHtml);

            return `
              <li class="row ${rowCls}">
                <span class="time">${esc(primary.start_time)}–${esc(primary.end_time)}</span>
                <div class="row-main">
                  <span class="row-title"><span class="subject-text">${esc(primary.subject)}</span> ${roomTag} ${badge}${extraBadge}</span>
                  ${metaParts.length ? `<span class="meta">${metaParts.join(" • ")}</span>` : ""}
                </div>
              </li>`;
          })
          .join("");
        return `
          <section class="subject-group">
            <h3 class="subject-title">${esc(formatShortDate(day, lang) || day)}</h3>
            <ul class="list">${allDayRows}${rows}</ul>
          </section>`;
      })
      .join("");

    return headerLink + groups;
  }

  _renderExamsPanel(examsState, entities, lang) {
    const headerLink = `
      <div class="panel-actions">
        <button type="button" class="action-link" data-nav="/calendar">${esc(t(lang, "open_exams_calendar"))}</button>
        ${entities.upcomingExams ? `<button type="button" class="link-title" data-more-info="${esc(entities.upcomingExams)}">${esc(t(lang, "sensor_details"))}</button>` : ""}
      </div>`;
    const exams = examsState?.attributes?.exams || [];
    if (!exams.length) {
      return `${headerLink}<p class="empty">${esc(t(lang, "no_exams"))}</p>`;
    }
    const rows = exams
      .map((ex) => {
        const typeStr = String(ex.type || "").trim();
        const typeLower = typeStr.toLowerCase();
        const customMap = this._config.exam_colors || {};
        const customMatch = Object.entries(customMap).find(
          ([k]) => k.toLowerCase() === typeLower
        );
        let color = safeColor(this._config.exam_other_color, DEFAULT_COLORS.exam_other_color);
        if (customMatch) {
          color = safeColor(customMatch[1], color);
        } else if (
          typeLower.includes("sprawdzian") ||
          typeLower.includes("praca klasowa") ||
          typeLower.includes("test")
        ) {
          color = safeColor(
            this._config.exam_sprawdzian_color,
            DEFAULT_COLORS.exam_sprawdzian_color
          );
        } else if (
          typeLower.includes("kartkówka") ||
          typeLower.includes("kartkowka") ||
          typeLower.includes("quiz")
        ) {
          color = safeColor(
            this._config.exam_kartkowka_color,
            DEFAULT_COLORS.exam_kartkowka_color
          );
        }
        const typeTag = typeStr
          ? `<span class="tag" style="background:${esc(color)}">${esc(typeStr)}</span> `
          : "";
        const details = [ex.content, ex.teacher].filter(Boolean).map(esc).join(" • ");
        return `
          <li class="row" style="border-left:3px solid ${esc(color)};background:color-mix(in srgb, ${esc(color)} 10%, var(--ev-surface))">
            <span class="time">${esc(formatShortDate(ex.deadline_at, lang) || ex.deadline_at)}</span>
            <div class="row-main">
              <span class="row-title">${typeTag}${esc(ex.subject || t(lang, "exam"))}</span>
              ${details ? `<span class="meta">${details}</span>` : ""}
            </div>
          </li>`;
      })
      .join("");
    return `${headerLink}<ul class="list">${rows}</ul>`;
  }

  _renderHomeworkPanel(homeworkState, entities, lang) {
    if (!homeworkState) {
      return `<p class="empty">${esc(t(lang, "hw_not_found"))}</p>`;
    }
    const navPath = `/todo?entity_id=${encodeURIComponent(entities.homework)}`;
    const headerLink = `<div class="panel-actions"><button type="button" class="action-link" data-nav="${esc(navPath)}">${esc(t(lang, "open_todo"))}</button></div>`;

    if (this._todoError) {
      return `${headerLink}<p class="empty" role="alert">${esc(t(lang, "error_hw"))} <button type="button" class="link-title" data-retry-homework>${esc(t(lang, "retry_hw"))}</button></p>`;
    }
    if (this._todoItems === null) {
      return `${headerLink}<p class="empty">${esc(t(lang, "loading_hw"))}</p>`;
    }
    if (!this._todoItems.length) {
      return `${headerLink}<p class="empty">${esc(t(lang, "no_hw"))}</p>`;
    }

    const pending = this._todoItems.filter((i) => i.status !== "completed");
    const completed = this._todoItems.filter((i) => i.status === "completed");

    const renderList = (items, isDone) =>
      items
        .map(
          (item) => `
          <li class="row ${isDone ? "done" : ""}">
            <span class="status-dot" aria-hidden="true">${isDone ? "✓" : "•"}</span>
            <div class="row-main">
              <span class="row-title">${esc(item.summary)}</span>
              ${item.due ? `<span class="meta">${esc(t(lang, "due_prefix"))} ${esc(formatShortDate(item.due, lang) || item.due)}</span>` : ""}
            </div>
          </li>`
        )
        .join("");

    let html = headerLink;
    if (pending.length) {
      html += `<section class="subject-group"><h3 class="subject-title">${esc(t(lang, "hw_upcoming"))}</h3><ul class="list">${renderList(pending, false)}</ul></section>`;
    }
    if (completed.length) {
      html += `<section class="subject-group"><h3 class="subject-title">${esc(t(lang, "hw_completed"))}</h3><ul class="list">${renderList(completed, true)}</ul></section>`;
    }
    return html;
  }

  _renderMessagesPanel(messagesState, lang) {
    const rawMessages = messagesState?.attributes?.messages || [];
    if (!rawMessages.length) {
      return `<p class="empty">${esc(t(lang, "no_messages"))}</p>`;
    }
    const messages = [...rawMessages].sort((a, b) =>
      String(b.sent_at || "").localeCompare(String(a.sent_at || ""))
    );
    const targetLang =
      this._config.translate_language ||
      this._hass?.language ||
      (typeof navigator !== "undefined" ? navigator.language?.split("-")[0] : "") ||
      "en";
    const translateIconSvg = `<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="currentColor"><path d="M12.87 15.07l-2.54-2.51.03-.03A17.52 17.52 0 0014.07 6H17V4h-7V2H8v2H1v2h11.17C11.5 7.92 10.44 9.75 9 11.35 8.07 10.32 7.3 9.19 6.69 8h-2c.73 1.63 1.73 3.17 2.98 4.56l-5.09 5.02L4 19l5-5 3.11 3.11.76-2.04zM18.5 10h-2L12 22h2l1.12-3h4.75L21 22h2l-4.5-12zm-2.62 7l1.62-4.33L19.12 17h-3.24z"/></svg>`;
    const rows = messages
      .map((m) => {
        const msgId = String(m.id ?? `${m.sent_at}_${m.subject}`);
        const isOpen = this._expandedMsgId === msgId;
        const plain = htmlToPlainText(m.content || "");
        const translateUrl = plain
          ? `https://translate.google.com/?sl=auto&tl=${encodeURIComponent(targetLang)}&text=${encodeURIComponent(plain.slice(0, 1800))}&op=translate`
          : "";
        const actionsHtml = plain
          ? `<div class="msg-actions">
              <a class="msg-action-btn" href="${esc(translateUrl)}" target="_blank" rel="noopener noreferrer" title="${esc(t(lang, "translate_title", { lang: targetLang }))}">${translateIconSvg}<span>${esc(t(lang, "translate_btn"))}</span></a>
              <button type="button" class="msg-action-btn" data-copy-text="${esc(plain)}" title="${esc(t(lang, "copy_title"))}">📋 <span>${esc(t(lang, "copy_btn"))}</span></button>
            </div>`
          : "";
        const bodyHtml = `<div class="msg-body" translate="yes" ${isOpen ? "" : "hidden"}>${actionsHtml}${
          m.content
            ? htmlToSafeParagraphs(m.content)
            : `<p class="meta">${esc(t(lang, "no_msg_content"))}</p>`
        }</div>`;
        return `
          <li class="msg-item ${m.is_read ? "" : "unread"}">
            <button type="button" class="msg-toggle" data-msg-id="${esc(msgId)}" aria-expanded="${isOpen}">
              <div class="row-main">
                <span class="row-title">${m.is_read ? "" : `<span class="tag">${esc(t(lang, "msg_new"))}</span> `}${m.withdrawn ? `<span class="tag tag-danger">${esc(t(lang, "msg_withdrawn"))}</span> ` : ""}${esc(m.subject)}</span>
                <span class="meta">${esc(m.sender)} • ${esc(formatShortDate(m.sent_at, lang))}</span>
              </div>
              <span class="chev" aria-hidden="true">${isOpen ? "▾" : "▸"}</span>
            </button>
            ${bodyHtml}
          </li>`;
      })
      .join("");
    return `<ul class="list">${rows}</ul>`;
  }

  _renderAttendancePanel(attendanceState, entities, lang) {
    if (!attendanceState) {
      return `<p class="empty">${esc(t(lang, "att_not_found"))}</p>`;
    }
    const a = attendanceState.attributes || {};
    const rate = a.rate_percent ?? 100;
    const rateColor = rate >= 90 ? "#2e7d32" : rate >= 75 ? "#d97706" : "#c62828";
    const unjustified = a.unjustified_absences || [];
    const portalUrl = a.portal_url || "";
    const canJustify = Boolean(a.justifications_enabled && portalUrl);
    const winDays = a.window_days || 30;

    const excuseBtn = canJustify
      ? `<a class="action-btn" href="${esc(portalUrl)}" target="_blank" rel="noopener noreferrer">${esc(t(lang, "write_excuse"))}</a>`
      : "";

    const unjustifiedHtml = unjustified.length
      ? `
        <section class="subject-group">
          <div class="subject-head">
            <h3 class="subject-title">${esc(t(lang, "unjustified_title", { days: winDays }))}</h3>
            ${excuseBtn}
          </div>
          <ul class="list">
            ${unjustified
              .map(
                (u) => `
              <li class="row">
                <span class="time">${esc(formatShortDate(u.date, lang))}</span>
                <div class="row-main">
                  <span class="row-title">${esc(u.subject || t(lang, "lesson"))}</span>
                  <span class="meta">${esc(t(lang, "lesson"))} ${esc(u.lesson_number)}${u.start_time ? ` (${esc(u.start_time)})` : ""} • ${esc(u.presence || t(lang, "absent"))}</span>
                </div>
              </li>`
              )
              .join("")}
          </ul>
        </section>`
      : `<div class="panel-actions"><span class="meta">${esc(t(lang, "no_unjustified", { days: winDays }))}</span>${excuseBtn}</div>`;

    const topics = a.today_topics || [];
    const topicsHtml = topics.length
      ? `
        <section class="subject-group">
          <h3 class="subject-title">${esc(t(lang, "today_topics_title"))}</h3>
          <ul class="list">
            ${topics
              .map(
                (tItem) => `
              <li class="row">
                <span class="time">${esc(tItem.start_time || `#${tItem.lesson_number}`)}</span>
                <div class="row-main">
                  <span class="row-title">${esc(tItem.subject || t(lang, "lesson"))}</span>
                  <span class="meta">${esc(tItem.topic || tItem.presence || "—")}</span>
                </div>
              </li>`
              )
              .join("")}
          </ul>
        </section>`
      : "";

    return `
      <div class="att-summary-card">
        ${renderGaugeSvg(rate, 0, 100, t(lang, "att_gauge_label", { days: winDays }), "%", rateColor)}
        <div class="att-stats-col">
          <div class="stat-grid-compact">
            <div class="stat-box"><span class="stat-num">${esc(a.window_present ?? a.present ?? 0)}</span><span class="stat-lbl">${esc(t(lang, "att_present"))}</span></div>
            <div class="stat-box"><span class="stat-num">${esc(a.window_absent ?? a.absent ?? 0)}</span><span class="stat-lbl">${esc(t(lang, "att_absent"))}</span></div>
            <div class="stat-box"><span class="stat-num">${esc(a.window_late ?? a.late ?? 0)}</span><span class="stat-lbl">${esc(t(lang, "att_late"))}</span></div>
            <div class="stat-box"><span class="stat-num">${esc(a.window_justified ?? a.justified ?? 0)}</span><span class="stat-lbl">${esc(t(lang, "att_justified"))}</span></div>
          </div>
          <div class="att-today-bar">
            <span class="meta"><strong>${esc(t(lang, "att_today_label"))}</strong> ${esc(t(lang, "att_today_summary", {
              present: a.present ?? 0,
              absent: a.absent ?? 0,
              late: a.late ?? 0,
              justified: a.justified ?? 0,
            }))}</span>
            <button type="button" class="link-title" data-more-info="${esc(entities.attendance)}">${esc(t(lang, "details_link"))}</button>
          </div>
        </div>
      </div>
      ${topicsHtml}
      ${unjustifiedHtml}`;
  }

  _renderLogPanel(studentInfoState, lang) {
    const items = studentInfoState?.attributes?.recent_log || [];
    if (!items.length) {
      return `<p class="empty">${esc(t(lang, "no_log"))}</p>`;
    }
    const kindBadge = {
      grade: { label: t(lang, "log_grade"), color: "#2e7d32" },
      message: { label: t(lang, "log_message"), color: "var(--ev-accent)" },
      schedule: { label: t(lang, "log_schedule"), color: "#d97706" },
      attendance: { label: t(lang, "log_attendance"), color: "#c62828" },
      exam: { label: t(lang, "log_exam"), color: "#8e24aa" },
      homework: { label: t(lang, "log_homework"), color: "#0d9488" },
    };
    const rows = items
      .map((item) => {
        const meta = kindBadge[item.kind] || { label: item.kind || t(lang, "log_update"), color: "var(--ev-accent)" };
        const ts = String(item.timestamp || "");
        const dateStr = formatShortDate(ts, lang);
        const timePart = ts.length >= 16 ? ts.slice(11, 16) : "";
        return `
          <li class="row log-row">
            <span class="time">${esc(dateStr)}${timePart ? ` ${esc(timePart)}` : ""}</span>
            <div class="row-main">
              <span class="row-title">
                <span class="tag" style="background:${esc(meta.color)}">${esc(meta.label)}</span>
                <button type="button" class="link-title" data-jump-tab="${esc(item.tab || "grades")}">${esc(item.title)}</button>
              </span>
              ${item.detail ? `<span class="meta">${esc(item.detail)}</span>` : ""}
            </div>
          </li>`;
      })
      .join("");
    return `<div class="panel-actions"><span class="meta">${esc(t(lang, "log_last_7d", { count: items.length }))}</span></div><ul class="list">${rows}</ul>`;
  }

  _renderBriefingStrip(entities, states, lang) {
    const personState = entities.person ? states[entities.person] : null;
    const nextLessonState = entities.nextLesson ? states[entities.nextLesson] : null;
    const unreadState = entities.unreadMessages ? states[entities.unreadMessages] : null;
    const latestGradeState = entities.latestGrade ? states[entities.latestGrade] : null;
    const unreadCount = unreadState ? Number(unreadState.state || 0) : 0;

    let personBadge = "";
    if (personState?.state && !["unavailable", "unknown"].includes(personState.state)) {
      const raw = personState.state;
      const label =
        raw === "home"
          ? t(lang, "briefing_home")
          : raw === "not_home"
            ? t(lang, "briefing_away")
            : `🏫 ${raw}`;
      personBadge = `<button type="button" class="briefing-pill" data-more-info="${esc(entities.person)}">${esc(label)}</button>`;
    }

    let highlightHtml = "";
    const nextVal = nextLessonState?.state;
    if (nextVal && !["unavailable", "unknown", "—", ""].includes(nextVal)) {
      const room = nextLessonState?.attributes?.room;
      const lessonText = room ? `${nextVal} (${t(lang, "room_prefix")} ${room})` : nextVal;
      highlightHtml = `<button type="button" class="briefing-highlight" data-more-info="${esc(entities.nextLesson)}">${esc(t(lang, "briefing_next", { lesson: lessonText }))}</button>`;
    } else if (unreadCount > 0) {
      highlightHtml = `<button type="button" class="briefing-highlight" data-jump-tab="messages">${esc(t(lang, "briefing_unread", { count: unreadCount }))}</button>`;
    } else if (Array.isArray(this._todoItems)) {
      const pendingHw = this._todoItems.filter((i) => i.status !== "completed").length;
      if (pendingHw > 0) {
        highlightHtml = `<button type="button" class="briefing-highlight" data-jump-tab="homework">${esc(t(lang, "briefing_hw_due", { count: pendingHw }))}</button>`;
      }
    }
    if (!highlightHtml && latestGradeState?.state && !["unavailable", "unknown", "—", ""].includes(latestGradeState.state)) {
      highlightHtml = `<button type="button" class="briefing-highlight" data-jump-tab="grades">${esc(t(lang, "briefing_latest_grade", { grade: latestGradeState.state }))}</button>`;
    }

    if (!personBadge && !highlightHtml) return "";
    return `<div class="briefing-strip">${personBadge}${highlightHtml}</div>`;
  }

  _renderInfoPanel(studentInfoState, gradesState, latestGradeState, milestonesHtml, entities, lang) {
    return `
      <div class="info-panel">
        <div class="kpi-row">
          <button type="button" class="kpi" data-more-info="${esc(entities.latestGrade)}">
            <span class="kpi-label">${esc(t(lang, "kpi_latest_grade"))}</span>
            <span class="kpi-val">${esc(latestGradeState?.state ?? "—")}</span>
          </button>
          <button type="button" class="kpi" data-more-info="${esc(entities.grades)}">
            <span class="kpi-label">${esc(t(lang, "kpi_grades"))}</span>
            <span class="kpi-val">${esc(gradesState?.state ?? "0")}</span>
          </button>
        </div>
        ${milestonesHtml || `<div class="empty">${esc(t(lang, "no_grades"))}</div>`}
      </div>
    `;
  }

  _render() {
    if (!this.shadowRoot) return;
    const openDetails = new Set(
      [...this.shadowRoot.querySelectorAll("details[data-persist][open]")]
        .map((detail) => detail.dataset.persist)
    );
    if (this._renderedTab) this._openDetailsByTab.set(this._renderedTab, openDetails);
    const detailsToRestore = this._openDetailsByTab.get(this._activeTab) || new Set();
    this._renderedTab = this._activeTab;
    const focused = this.shadowRoot.activeElement;
    const focusAttribute = focused && ["data-tab", "data-trend", "data-toggle-gpa-history", "data-more-info", "data-msg-id"]
      .find((name) => focused.hasAttribute(name));
    const focusedDetail = focused?.tagName === "SUMMARY" && focused.parentElement?.dataset.persist;
    const focusSelector = focusAttribute
      ? `[${focusAttribute}="${CSS.escape(focused.getAttribute(focusAttribute))}"]`
      : focusedDetail ? `details[data-persist="${CSS.escape(focusedDetail)}"] > summary` : "";
    const prevScrollTop =
      this.shadowRoot.querySelector('[role="tabpanel"]:not([hidden]) .panel-body')
        ?.scrollTop || 0;
    const hass = this._hass;
    const lang = getLang(hass, this._config);
    const entities = resolveEntities(hass, this._config);
    const states = hass?.states || {};

    const gradesState = entities.grades ? states[entities.grades] : null;
    const latestGradeState = entities.latestGrade ? states[entities.latestGrade] : null;
    const nextLessonState = entities.nextLesson ? states[entities.nextLesson] : null;
    const messagesState = entities.unreadMessages ? states[entities.unreadMessages] : null;
    const attendanceState = entities.attendance ? states[entities.attendance] : null;
    const luckyState = entities.luckyNumber ? states[entities.luckyNumber] : null;
    const studentInfoState = entities.studentInfo ? states[entities.studentInfo] : null;
    const examsState = entities.upcomingExams ? states[entities.upcomingExams] : null;
    const homeworkState = entities.homework ? states[entities.homework] : null;

    const title =
      this._config.title ||
      (gradesState?.attributes?.friendly_name
        ? gradesState.attributes.friendly_name.replace(/\s+(?:Grades count|Liczba ocen)$/i, "")
        : "eduVULCAN");

    const schoolSubtitle = studentInfoState?.attributes?.school_short || "";
    const unreadCount = messagesState ? Number(messagesState.state || 0) : 0;

    const pupilNumber = studentInfoState?.attributes?.pupil_number;
    const isMyLuckyDay =
      luckyState?.state &&
      pupilNumber !== undefined &&
      pupilNumber !== null &&
      String(luckyState.state) === String(pupilNumber);
    const luckyBannerHtml = isMyLuckyDay
      ? `<div class="lucky-banner">${esc(t(lang, "lucky_banner", { num: luckyState.state }))}</div>`
      : "";

    const milestones = [];
    const termPct = studentInfoState?.attributes?.term_progress_percent;
    const termDays = studentInfoState?.attributes?.term_days_left;
    const curPeriod = studentInfoState?.attributes?.current_period;
    if (termPct !== undefined) {
      milestones.push(
        `<span class="milestone-pill">${esc(t(lang, "milestone_term", { num: curPeriod?.number ?? "", pct: termPct, days: termDays }))}</span>`
      );
    }
    const attStreak = attendanceState?.attributes?.perfect_streak_days;
    if (attStreak >= 2) {
      milestones.push(`<span class="milestone-pill good">${esc(t(lang, "milestone_att_streak", { days: attStreak }))}</span>`);
    }
    const gradeStreak = gradesState?.attributes?.analytics?.high_grade_streak;
    if (gradeStreak >= 2) {
      milestones.push(`<span class="milestone-pill good">${esc(t(lang, "milestone_grade_streak", { count: gradeStreak }))}</span>`);
    }
    if (Array.isArray(this._todoItems)) {
      const pendingHw = this._todoItems.filter((i) => i.status !== "completed").length;
      if (pendingHw === 0 && this._todoItems.length > 0) {
        milestones.push(`<span class="milestone-pill good">${esc(t(lang, "milestone_hw_done"))}</span>`);
      } else if (pendingHw > 0) {
        milestones.push(`<span class="milestone-pill">${esc(t(lang, "milestone_hw_due", { count: pendingHw }))}</span>`);
      }
    }
    const nowMs = Date.now();
    const weekAheadMs = nowMs + 7 * 86400000;
    const exams7d = (examsState?.attributes?.exams || []).filter((e) => {
      const tMs = Date.parse(e.deadline_at);
      return !Number.isNaN(tMs) && tMs >= nowMs - 86400000 && tMs <= weekAheadMs;
    }).length;
    const changes7d = (nextLessonState?.attributes?.changes || []).filter((c) => {
      const tMs = Date.parse(c.date);
      return !Number.isNaN(tMs) && tMs >= nowMs - 86400000 && tMs <= weekAheadMs;
    }).length;
    if (exams7d > 0 || changes7d > 0) {
      const parts = [];
      if (exams7d > 0) {
        parts.push(
          lang === "pl"
            ? `${exams7d} ${plPlural(exams7d, "sprawdzian", "sprawdziany", "sprawdzianów")}`
            : lang === "uk"
              ? `${exams7d} ${slavicPlural(exams7d, "контрольна", "контрольні", "контрольних")}`
              : lang === "ru"
                ? `${exams7d} ${slavicPlural(exams7d, "контрольная", "контрольные", "контрольных")}`
                : t(lang, "milestone_exams_count", { count: exams7d, s: exams7d > 1 ? "s" : "" })
        );
      }
      if (changes7d > 0) {
        parts.push(
          lang === "pl"
            ? `${changes7d} ${plPlural(changes7d, "zmiana w planie", "zmiany w planie", "zmian w planie")}`
            : lang === "uk"
              ? `${changes7d} ${slavicPlural(changes7d, "зміна в розкладі", "зміни в розкладі", "змін у розкладі")}`
              : lang === "ru"
                ? `${changes7d} ${slavicPlural(changes7d, "изменение в расписании", "изменения в расписании", "изменений в расписании")}`
                : t(lang, "milestone_changes_count", { count: changes7d, s: changes7d > 1 ? "s" : "" })
        );
      }
      milestones.push(`<span class="milestone-pill">${esc(t(lang, "milestone_next_7d", { parts: parts.join(" • ") }))}</span>`);
    }
    const milestonesHtml = milestones.length
      ? `<details data-persist="highlights"><summary class="meta">${esc(t(lang, "highlights"))}</summary><div class="milestones-row">${milestones.join("")}</div></details>`
      : "";

    const panels = {
      grades: () => this._renderGradesPanel(gradesState, entities, lang),
      schedule: () => this._renderSchedulePanel(nextLessonState, lang),
      exams: () => this._renderExamsPanel(examsState, entities, lang),
      homework: () => this._renderHomeworkPanel(homeworkState, entities, lang),
      messages: () => this._renderMessagesPanel(messagesState, lang),
      attendance: () => this._renderAttendancePanel(attendanceState, entities, lang),
      log: () => this._renderLogPanel(studentInfoState, lang),
      info: () => this._renderInfoPanel(studentInfoState, gradesState, latestGradeState, milestonesHtml, entities, lang),
    };
    const briefingHtml = this._renderBriefingStrip(entities, states, lang);

    const canceledColor = safeColor(this._config.canceled_color, DEFAULT_COLORS.canceled_color);
    const addedColor = safeColor(this._config.added_color, DEFAULT_COLORS.added_color);
    const subColor = safeColor(this._config.sub_color, DEFAULT_COLORS.sub_color);

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          --ev-accent: var(--primary-color, #2b59c3);
          --ev-border: var(--divider-color, rgba(127, 127, 127, 0.25));
          --ev-muted: var(--secondary-text-color, #727272);
          --ev-surface: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
          --ev-canceled: ${canceledColor};
          --ev-added: ${addedColor};
          --ev-sub: ${subColor};
        }
        article.card {
          container-type: inline-size;
          padding: 16px;
          color: var(--primary-text-color);
        }
        header.card-header {
          display: flex;
          flex-wrap: wrap;
          align-items: baseline;
          justify-content: space-between;
          gap: 8px;
          margin-bottom: 12px;
        }
        .title-btn {
          background: transparent;
          border: 0;
          padding: 0;
          margin: 0;
          color: inherit;
          font: inherit;
          cursor: pointer;
          text-align: left;
        }
        .title-btn:hover h2.title {
          color: var(--ev-accent);
        }
        h2.title {
          margin: 0;
          font-size: 1.25rem;
          font-weight: 600;
          display: inline;
        }
        .header-meta {
          display: flex;
          gap: 8px;
          align-items: center;
        }
        .briefing-strip {
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 8px;
          margin-bottom: 10px;
          padding: 6px 10px;
          border-radius: 10px;
          background: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
          font-size: 13px;
        }
        .briefing-pill,
        .briefing-highlight {
          appearance: none;
          border: 0;
          background: transparent;
          color: var(--primary-text-color);
          font: inherit;
          padding: 2px 4px;
          cursor: pointer;
          text-align: left;
        }
        .briefing-pill {
          font-weight: 600;
        }
        .briefing-highlight {
          color: var(--secondary-text-color);
        }
        .kpi-row {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 8px;
          margin-bottom: 14px;
        }
        @container (min-width: 420px) {
          .briefing-strip {
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 8px;
          margin-bottom: 10px;
          padding: 6px 10px;
          border-radius: 10px;
          background: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
          font-size: 13px;
        }
        .briefing-pill,
        .briefing-highlight {
          appearance: none;
          border: 0;
          background: transparent;
          color: var(--primary-text-color);
          font: inherit;
          padding: 2px 4px;
          cursor: pointer;
          text-align: left;
        }
        .briefing-pill {
          font-weight: 600;
        }
        .briefing-highlight {
          color: var(--secondary-text-color);
        }
        .kpi-row {
            grid-template-columns: repeat(4, minmax(0, 1fr));
          }
        }
        .kpi {
          background: var(--ev-surface);
          border: 0;
          border-radius: 10px;
          padding: 8px 10px;
          text-align: left;
          color: inherit;
          font: inherit;
          cursor: pointer;
        }
        .kpi:hover {
          outline: 1px solid var(--ev-accent);
        }
        .kpi-label {
          display: block;
          font-size: 0.72rem;
          color: var(--ev-muted);
          text-transform: uppercase;
          letter-spacing: 0.03em;
        }
        .kpi-val {
          display: block;
          font-size: 0.98rem;
          font-weight: 600;
          margin-top: 2px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .tablist {
          display: flex;
          overflow-x: auto;
          scrollbar-width: thin;
          border-bottom: 1px solid var(--ev-border);
          margin-bottom: 12px;
          gap: 4px;
        }
        [role="tab"] {
          position: relative;
          flex: none;
          background: transparent;
          border: 0;
          color: var(--ev-muted);
          cursor: pointer;
          font: inherit;
          font-size: 0.9rem;
          padding: 8px 12px 10px;
          white-space: nowrap;
        }
        [role="tab"][aria-selected="true"] {
          color: var(--ev-accent);
        }
        [role="tab"][aria-selected="true"]::after {
          content: "";
          position: absolute;
          inset: auto 4px 0;
          border-block-end: 3px solid var(--ev-accent);
        }
        [role="tab"]:focus-visible {
          outline: 2px solid var(--ev-accent);
          outline-offset: -2px;
          border-radius: 4px;
        }
        .panel-body {
          padding-right: 4px;
        }
        .panel-actions {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          margin-bottom: 10px;
        }
        .action-link, .link-title {
          background: transparent;
          border: 0;
          padding: 0;
          color: var(--ev-accent);
          cursor: pointer;
          font: inherit;
          font-size: 0.82rem;
          font-weight: 600;
          text-decoration: none;
        }
        .action-btn {
          display: inline-flex;
          align-items: center;
          padding: 5px 10px;
          border-radius: 6px;
          background: var(--ev-accent);
          color: #fff;
          font-size: 0.78rem;
          font-weight: 600;
          text-decoration: none;
        }
        .analytics-card {
          display: grid;
          grid-template-columns: 1fr;
          gap: 10px;
          background: var(--ev-surface);
          border-radius: 10px;
          padding: 8px 10px;
          margin-bottom: 8px;
        }
        @container (min-width: 400px) {
          .analytics-card {
            grid-template-columns: 112px 1fr;
            align-items: center;
          }
          .summary-side {
            grid-column: 1 / -1;
          }
        }
        @container (min-width: 680px) {
          .analytics-card {
            grid-template-columns: 112px 1.2fr 1fr;
            align-items: center;
          }
          .summary-side {
            grid-column: auto;
          }
        }
        .gauge-wrap {
          display: flex;
          flex-direction: column;
          align-items: center;
        }
        .gauge-btn {
          background: transparent;
          border: 0;
          padding: 4px;
          border-radius: 8px;
          color: inherit;
          font: inherit;
          cursor: pointer;
        }
        .gauge-btn:hover {
          background: rgba(127, 127, 127, 0.12);
        }
        .gauge-svg {
          width: 110px;
          height: 64px;
        }
        .gauge-val {
          font-size: 16px;
          font-weight: 700;
          fill: var(--primary-text-color);
        }
        .gauge-lbl {
          font-size: 0.74rem;
          color: var(--ev-muted);
          margin-top: 2px;
        }
        .trend-box {
          min-width: 0;
        }
        .trend-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 6px;
        }
        .seg-btns {
          display: inline-flex;
          gap: 4px;
        }
        .seg-btn {
          background: transparent;
          border: 1px solid var(--ev-border);
          border-radius: 4px;
          padding: 2px 6px;
          font-size: 0.72rem;
          color: var(--ev-muted);
          cursor: pointer;
        }
        .seg-btn.active {
          background: var(--ev-accent);
          border-color: var(--ev-accent);
          color: #fff;
        }
        .bar-chart {
          display: flex;
          align-items: flex-end;
          gap: 6px;
          height: 70px;
        }
        .bar-col {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 2px;
          min-width: 0;
        }
        .bar-val {
          font-size: 0.68rem;
          font-weight: 600;
        }
        .bar-track {
          width: 100%;
          max-width: 22px;
          height: 36px;
          background: var(--ev-border);
          border-radius: 4px;
          display: flex;
          align-items: flex-end;
          overflow: hidden;
        }
        .bar-fill {
          width: 100%;
          background: var(--ev-accent);
          border-radius: 4px;
        }
        .bar-lbl {
          font-size: 0.68rem;
          color: var(--ev-muted);
        }
        .subject-group + .subject-group {
          margin-top: 12px;
        }
        .subject-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          margin-bottom: 6px;
        }
        h3.subject-title {
          margin: 0;
          font-size: 0.85rem;
          font-weight: 600;
          color: var(--ev-muted);
          text-transform: uppercase;
          letter-spacing: 0.03em;
        }
        .avg-pill {
          font-size: 0.74rem;
          font-weight: 600;
          padding: 2px 6px;
          border-radius: 999px;
          background: var(--ev-surface);
          color: var(--ev-accent);
        }
        .avg-btn {
          border: 0;
          font-family: inherit;
          cursor: pointer;
        }
        .avg-btn:hover {
          outline: 1px solid var(--ev-accent);
        }
        ul.list {
          list-style: none;
          margin: 0;
          padding: 0;
          display: flex;
          flex-direction: column;
          gap: 6px;
        }
        .grade-row, .row {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 6px 8px;
          border-radius: 8px;
          background: var(--ev-surface);
        }
        .msg-item {
          border-radius: 8px;
          background: var(--ev-surface);
          overflow: hidden;
        }
        .msg-item.unread {
          border-left: 3px solid var(--ev-accent);
        }
        .msg-toggle {
          width: 100%;
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          padding: 8px 10px;
          background: transparent;
          border: 0;
          color: inherit;
          font: inherit;
          text-align: left;
          cursor: pointer;
        }
        .chev {
          color: var(--ev-muted);
          font-size: 0.85rem;
          flex: none;
        }
        .msg-body {
          padding: 0 10px 10px;
          border-top: 1px solid var(--ev-border);
          font-size: 0.86rem;
          line-height: 1.45;
          user-select: text;
          -webkit-user-select: text;
          cursor: text;
        }
        .msg-para {
          margin: 8px 0 0;
          user-select: text;
          -webkit-user-select: text;
        }
        .msg-actions {
          display: flex;
          justify-content: flex-end;
          gap: 6px;
          padding-top: 8px;
        }
        .msg-action-btn {
          display: inline-flex;
          align-items: center;
          gap: 4px;
          padding: 3px 8px;
          border-radius: 6px;
          border: 1px solid var(--ev-border);
          background: transparent;
          color: var(--ev-accent);
          font: inherit;
          font-size: 0.75rem;
          font-weight: 600;
          text-decoration: none;
          cursor: pointer;
        }
        .msg-action-btn:hover {
          background: rgba(127, 127, 127, 0.12);
        }
        .row.done {
          opacity: 0.65;
          text-decoration: line-through;
        }
        .row.canceled {
          opacity: 0.75;
          border-left: 3px solid var(--ev-canceled);
        }
        .row.canceled .subject-text, .strike {
          text-decoration: line-through;
        }
        .row.added {
          border-left: 3px solid var(--ev-added);
          background: color-mix(in srgb, var(--ev-added) 12%, var(--ev-surface));
        }
        .row.sub {
          border-left: 3px solid var(--ev-sub);
          background: color-mix(in srgb, var(--ev-sub) 12%, var(--ev-surface));
        }
        .row.extra {
          border-left: 3px solid #0d9488;
          background: color-mix(in srgb, #0d9488 10%, var(--ev-surface));
        }
        .row.all-day {
          border-left: 3px solid var(--ev-accent);
          background: color-mix(in srgb, var(--ev-accent) 12%, var(--ev-surface));
        }
        .tag.tag-danger {
          background: var(--ev-canceled);
        }
        .tag.tag-success {
          background: var(--ev-added);
        }
        .tag.tag-warn {
          background: var(--ev-sub);
        }
        .tag.tag-extra {
          background: #0d9488;
        }
        .tag.tag-info {
          background: var(--ev-accent);
        }
        .tag.tag-room {
          background: var(--ev-border);
          color: var(--primary-text-color);
          border: 1px solid var(--ev-border);
        }
        .badge {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          min-width: 32px;
          padding: 2px 8px;
          border-radius: 6px;
          font-weight: 600;
          font-size: 0.9rem;
          background: var(--ev-accent);
          color: #fff;
        }
        .tag {
          display: inline-block;
          font-size: 0.72rem;
          font-weight: 600;
          padding: 1px 6px;
          border-radius: 4px;
          background: var(--ev-accent);
          color: #fff;
          vertical-align: middle;
        }
        .time {
          font-size: 0.82rem;
          font-weight: 600;
          min-width: 82px;
          color: var(--ev-accent);
        }
        .row-main {
          display: flex;
          flex-direction: column;
          min-width: 0;
        }
        .row-title {
          font-size: 0.92rem;
          font-weight: 500;
        }
        .meta {
          font-size: 0.8rem;
          color: var(--ev-muted);
        }
        .att-summary-card {
          display: grid;
          grid-template-columns: 1fr;
          gap: 10px;
          background: var(--ev-surface);
          border-radius: 10px;
          padding: 8px 10px;
          margin-bottom: 10px;
        }
        @container (min-width: 420px) {
          .att-summary-card {
            grid-template-columns: 112px 1fr;
            align-items: center;
          }
        }
        .att-stats-col {
          display: flex;
          flex-direction: column;
          gap: 6px;
          min-width: 0;
        }
        .att-today-bar {
          display: flex;
          flex-wrap: wrap;
          justify-content: space-between;
          align-items: center;
          gap: 6px;
          padding: 0 2px;
        }
        .stat-grid, .stat-grid-compact {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 6px;
        }
        @container (min-width: 360px) {
          .stat-grid, .stat-grid-compact {
            grid-template-columns: repeat(4, minmax(0, 1fr));
          }
        }
        .stat-box {
          background: var(--ev-surface);
          border-radius: 8px;
          padding: 6px 8px;
          text-align: center;
        }
        .stat-num {
          display: block;
          font-size: 1.08rem;
          font-weight: 700;
        }
        .stat-lbl {
          font-size: 0.72rem;
          color: var(--ev-muted);
        }
        .gpa-history-svg {
          width: 100%;
          height: 110px;
          display: block;
        }
        .gpa-lbl {
          font-size: 9px;
          fill: var(--ev-muted);
        }
        .empty {
          margin: 8px 0;
          color: var(--ev-muted);
          font-size: 0.9rem;
        }
        .lucky-banner {
          background: linear-gradient(90deg, rgba(46, 125, 50, 0.22), rgba(13, 148, 136, 0.18));
          border: 1px solid #2e7d32;
          color: var(--primary-text-color);
          border-radius: 8px;
          padding: 7px 10px;
          font-size: 0.86rem;
          font-weight: 600;
          margin-bottom: 10px;
        }
        .milestones-row, .insights-row, .dist-row {
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
          margin-bottom: 10px;
        }
        .dist-row {
          margin-top: 6px;
          margin-bottom: 0;
        }
        .milestone-pill, .insight-pill, .dist-pill, .delta-pill {
          font-size: 0.75rem;
          font-weight: 600;
          padding: 3px 8px;
          border-radius: 999px;
          background: var(--ev-surface);
          color: var(--primary-text-color);
        }
        .dist-pill {
          border: 1px solid var(--ev-border);
        }
        .milestone-pill.good, .insight-pill.good, .delta-pill.up {
          background: rgba(46, 125, 50, 0.16);
          color: #4caf50;
        }
        .insight-pill.warn, .delta-pill.down {
          background: rgba(217, 119, 6, 0.16);
          color: #f59e0b;
        }
        .insights-row {
          margin-top: 6px;
          margin-bottom: 0;
        }
        .trend-bars-wrap {
          position: relative;
          height: 54px;
          box-sizing: border-box;
        }
        .trend-bars {
          display: flex;
          align-items: flex-end;
          gap: 8px;
          height: 100%;
        }
        .tbar-col {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          height: 100%;
          justify-content: flex-end;
          min-width: 0;
        }
        .tbar-val {
          font-size: 0.7rem;
          font-weight: 600;
          line-height: 1.1;
          margin-bottom: 2px;
        }
        .tbar-track {
          width: 100%;
          max-width: 36px;
          flex: 1;
          display: flex;
          align-items: flex-end;
          background: rgba(127, 127, 127, 0.14);
          border-radius: 4px;
          overflow: hidden;
        }
        .tbar-fill {
          width: 100%;
          border-radius: 4px;
        }
        .tbar-lbl {
          font-size: 0.68rem;
          color: var(--ev-muted);
          margin-top: 2px;
        }
        .compare-card {
          background: var(--ev-surface);
          border-radius: 10px;
          padding: 8px 10px;
          margin-bottom: 10px;
        }
        .compare-summary {
          cursor: pointer;
          list-style: none;
          margin-bottom: 0;
        }
        .subject-summary::after {
          content: "▸";
          color: var(--ev-muted);
        }
        details[open] > .subject-summary::after {
          content: "▾";
        }
        .compare-card[open] .compare-summary {
          margin-bottom: 6px;
        }
        .compare-list {
          display: grid;
          grid-template-columns: 1fr;
          gap: 5px 14px;
        }
        @container (min-width: 620px) {
          .compare-list {
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }
        }
        .compare-row {
          display: grid;
          grid-template-columns: minmax(90px, 1.1fr) 1.5fr auto;
          align-items: center;
          gap: 8px;
        }
        .compare-name {
          font-size: 0.78rem;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          text-align: left;
        }
        .compare-track {
          position: relative;
          height: 10px;
          background: var(--ev-border);
          border-radius: 999px;
          overflow: hidden;
        }
        .compare-target {
          position: absolute;
          left: 75%;
          top: 0;
          bottom: 0;
          width: 1.5px;
          background: #2e7d32;
          opacity: 0.7;
          z-index: 1;
        }
        .compare-fill {
          height: 100%;
          border-radius: 999px;
        }
        .compare-val {
          font-size: 0.78rem;
          font-weight: 600;
          min-width: 58px;
          text-align: right;
        }
      </style>
      <ha-card>
        <article class="card">
          <header class="card-header">
            <button type="button" class="title-btn" data-more-info="${esc(entities.studentInfo || entities.grades)}">
              <h2 class="title">${esc(title)}</h2>
              ${schoolSubtitle ? `<span class="meta"> • ${esc(schoolSubtitle)}</span>` : ""}
            </button>
            <div class="header-meta">
              ${luckyState?.state ? `<button type="button" class="link-title" data-more-info="${esc(entities.luckyNumber)}">${esc(t(lang, "lucky_header", { num: luckyState.state }))}</button>` : ""}
            </div>
          </header>
          ${luckyBannerHtml}
          ${briefingHtml}

          <div class="tablist" role="tablist" aria-label="${esc(t(lang, "tablist_aria"))}">
            ${TAB_IDS.map((tabId) => {
              const selected = tabId === this._activeTab;
              const label = t(lang, `tab_${tabId}`);
              const badge = tabId === "messages" && unreadCount > 0 ? ` (${unreadCount})` : "";
              return `<button type="button" role="tab" id="tab-${tabId}" data-tab="${tabId}" aria-selected="${selected}" tabindex="${selected ? 0 : -1}">${esc(label + badge)}</button>`;
            }).join("")}
          </div>

          <div role="tabpanel" aria-labelledby="tab-${this._activeTab}" tabindex="0">
            <div class="panel-body">${panels[this._activeTab]()}</div>
          </div>
        </article>
      </ha-card>
    `;

    const tablist = this.shadowRoot.querySelector('[role="tablist"]');
    this.shadowRoot.querySelectorAll("details[data-persist]").forEach((detail) => {
      detail.open = detailsToRestore.has(detail.dataset.persist);
    });
    if (focusSelector) this.shadowRoot.querySelector(focusSelector)?.focus({ preventScroll: true });
    tablist?.addEventListener("keydown", (e) => this._onTabKeyDown(e));
    this.shadowRoot.querySelectorAll('[role="tab"]').forEach((btn) => {
      btn.addEventListener("click", () => this._selectTab(btn.dataset.tab, true));
    });
    this.shadowRoot.querySelectorAll("[data-more-info]").forEach((el) => {
      el.addEventListener("click", () => this._openMoreInfo(el.dataset.moreInfo));
    });
    this.shadowRoot.querySelectorAll("[data-nav]").forEach((el) => {
      el.addEventListener("click", () => this._navigate(el.dataset.nav));
    });
    this.shadowRoot.querySelectorAll("[data-jump-tab]").forEach((el) => {
      el.addEventListener("click", () => this._selectTab(el.dataset.jumpTab, true));
    });
    this.shadowRoot.querySelector("[data-retry-homework]")?.addEventListener("click", () => {
      this._todoError = false;
      this._syncTodoItems();
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-copy-text]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const text = btn.dataset.copyText || "";
        try {
          await navigator.clipboard.writeText(text);
          const lbl = btn.querySelector("span");
          if (lbl) {
            const orig = lbl.textContent;
            lbl.textContent = t(lang, "copied_btn");
            setTimeout(() => {
              lbl.textContent = orig;
            }, 1500);
          }
        } catch {
          // Clipboard API unavailable
        }
      });
    });
    this.shadowRoot.querySelectorAll("[data-trend]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._gradeTrendMode = btn.dataset.trend;
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-toggle-gpa-history]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._showGpaHistory = !this._showGpaHistory;
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-msg-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.msgId;
        const nextId = this._expandedMsgId === id ? null : id;
        this._expandedMsgId = nextId;
        this.shadowRoot.querySelectorAll("[data-msg-id]").forEach((other) => {
          const isOpen = other.dataset.msgId === nextId;
          other.setAttribute("aria-expanded", String(isOpen));
          const chev = other.querySelector(".chev");
          if (chev) chev.textContent = isOpen ? "▾" : "▸";
          const body = other.parentElement?.querySelector(".msg-body");
          if (body) body.hidden = !isOpen;
        });
      });
    });

    if (prevScrollTop > 0) {
      const activeBody = this.shadowRoot.querySelector(
        '[role="tabpanel"]:not([hidden]) .panel-body'
      );
      if (activeBody) activeBody.scrollTop = prevScrollTop;
    }
  }
}

class EduVulcanCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _emitConfig(updated) {
    this._config = updated;
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: updated },
        bubbles: true,
        composed: true,
      })
    );
  }

  _render() {
    if (!this.shadowRoot) return;
    const lang = getLang(this._hass, this._config);
    const states = this._hass?.states || {};
    const studentInfoEntities = Object.keys(states).filter(
      (id) => id.startsWith("sensor.") && id.endsWith("_student_info")
    );
    const gradeEntities = Object.keys(states).filter(
      (id) => id.startsWith("sensor.") && id.endsWith("_grades_count")
    );
    const studentEntities = studentInfoEntities.length ? studentInfoEntities : gradeEntities;
    const currentEntity =
      this._config.student_info_entity || this._config.grades_entity || this._config.entity || "";
    const personEntities = Object.keys(states).filter((id) => id.startsWith("person."));
    const currentPerson = this._config.person_entity || "";

    const colorFields = [
      { key: "canceled_color", label: t(lang, "ed_color_canceled") },
      { key: "added_color", label: t(lang, "ed_color_added") },
      { key: "sub_color", label: t(lang, "ed_color_sub") },
      { key: "exam_sprawdzian_color", label: t(lang, "ed_color_sprawdzian") },
      { key: "exam_kartkowka_color", label: t(lang, "ed_color_kartkowka") },
      { key: "exam_other_color", label: t(lang, "ed_color_other") },
    ];

    this.shadowRoot.innerHTML = `
      <style>
        .editor { display: flex; flex-direction: column; gap: 12px; padding: 8px 0; }
        label { display: flex; flex-direction: column; gap: 4px; font-size: 0.9rem; }
        input, select { padding: 8px; border-radius: 6px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color, #000); font: inherit; }
        .color-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
        .color-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 0.85rem; padding: 4px 8px; border: 1px solid var(--divider-color, #ccc); border-radius: 6px; }
        .color-item input[type="color"] { padding: 0; width: 32px; height: 26px; border: 0; background: transparent; cursor: pointer; }
        .reset-btn { align-self: flex-start; padding: 6px 10px; border-radius: 6px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: inherit; cursor: pointer; font: inherit; font-size: 0.82rem; }
      </style>
      <div class="editor">
        <label>
          ${esc(t(lang, "ed_student"))}
          <select id="student-entity">
            <option value="">${esc(t(lang, "ed_auto_student"))}</option>
            ${studentEntities
              .map(
                (id) =>
                  `<option value="${esc(id)}" ${id === currentEntity ? "selected" : ""}>${esc(
                    states[id]?.attributes?.friendly_name || id
                  )}</option>`
              )
              .join("")}
          </select>
        </label>
        <label>
          ${esc(t(lang, "ed_person"))}
          <select id="person-entity">
            <option value="">${esc(t(lang, "ed_no_person"))}</option>
            ${personEntities
              .map(
                (id) =>
                  `<option value="${esc(id)}" ${id === currentPerson ? "selected" : ""}>${esc(
                    states[id]?.attributes?.friendly_name || id
                  )}</option>`
              )
              .join("")}
          </select>
        </label>
        <label>
          ${esc(t(lang, "ed_title"))}
          <input id="title" type="text" value="${esc(this._config.title || "")}" placeholder="${esc(t(lang, "ed_title_ph"))}" />
        </label>
        <div class="color-grid">
          ${colorFields
            .map(
              (f) => `
            <label class="color-item">
              <span>${esc(f.label)}</span>
              <input type="color" data-color-key="${esc(f.key)}" value="${esc(safeColor(this._config[f.key], DEFAULT_COLORS[f.key]))}" />
            </label>`
            )
            .join("")}
        </div>
        <button type="button" id="reset-colors" class="reset-btn">${esc(t(lang, "ed_reset_colors"))}</button>
      </div>
    `;

    this.shadowRoot.getElementById("student-entity")?.addEventListener("change", (e) => {
      const next = { ...this._config };
      delete next.student_info_entity;
      delete next.grades_entity;
      if (e.target.value) {
        if (e.target.value.endsWith("_student_info")) {
          next.student_info_entity = e.target.value;
        } else {
          next.grades_entity = e.target.value;
        }
      }
      this._emitConfig(next);
    });

    this.shadowRoot.getElementById("person-entity")?.addEventListener("change", (e) => {
      const next = { ...this._config };
      if (e.target.value) next.person_entity = e.target.value;
      else delete next.person_entity;
      this._emitConfig(next);
    });

    this.shadowRoot.getElementById("title")?.addEventListener("input", (e) => {
      const next = { ...this._config };
      if (e.target.value) next.title = e.target.value;
      else delete next.title;
      this._emitConfig(next);
    });

    this.shadowRoot.querySelectorAll("[data-color-key]").forEach((input) => {
      input.addEventListener("input", (e) => {
        const key = e.target.dataset.colorKey;
        const next = { ...this._config, [key]: e.target.value };
        this._emitConfig(next);
      });
    });

    this.shadowRoot.getElementById("reset-colors")?.addEventListener("click", () => {
      const next = { ...this._config };
      for (const f of colorFields) delete next[f.key];
      delete next.exam_colors;
      this._emitConfig(next);
      this._render();
    });
  }
}

if (!customElements.get(CARD_TAG)) {
  customElements.define(CARD_TAG, EduVulcanCard);
}
if (!customElements.get(EDITOR_TAG)) {
  customElements.define(EDITOR_TAG, EduVulcanCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === CARD_TAG)) {
  window.customCards.push({
    type: CARD_TAG,
    name: "eduVULCAN Card",
    description: "Displays grades, schedule, homework, messages, and attendance from eduVULCAN.",
    preview: true,
  });
}
