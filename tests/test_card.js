const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const elements = new Map();
class HTMLElement {
  attachShadow() {
    this.shadowRoot = {
      activeElement: null,
      innerHTML: "",
      querySelector: () => null,
      querySelectorAll: () => [],
    };
  }
}
const context = {
  HTMLElement,
  customElements: {
    define: (name, value) => elements.set(name, value),
    get: (name) => elements.get(name),
  },
  window: { customCards: [] },
  CSS: { escape: (value) => value },
  console,
};
vm.runInNewContext(
  readFileSync(path.join(__dirname, "..", "custom_components", "eduvulcan", "frontend", "eduvulcan-card.js"), "utf8"),
  context
);
const Card = elements.get("eduvulcan-card");

function state(value = "1", updated = "1") {
  return { state: value, last_updated: updated, attributes: { by_subject: {} } };
}

function deferred() {
  let resolve;
  let reject;
  const promise = new Promise((ok, fail) => { resolve = ok; reject = fail; });
  return { promise, resolve, reject };
}

const flush = () => new Promise(setImmediate);

test("student switches invalidate in-flight homework and fetch the new entity", async () => {
  const card = new Card();
  card._render = () => {};
  const requests = [];
  const states = {
    "sensor.a_grades_count": state(),
    "sensor.b_grades_count": state(),
    "todo.a_homework": state(),
    "todo.b_homework": state(),
  };
  const hass = {
    states,
    callWS: ({ entity_id }) => {
      const request = deferred();
      requests.push({ entity_id, ...request });
      return request.promise;
    },
  };
  card.setConfig({ grades_entity: "sensor.a_grades_count" });
  card.hass = hass;
  card.setConfig({ grades_entity: "sensor.b_grades_count" });
  assert.deepEqual(requests.map((request) => request.entity_id), ["todo.a_homework", "todo.b_homework"]);
  requests[1].resolve({ items: [{ summary: "B" }] });
  await flush();
  requests[0].resolve({ items: [{ summary: "A" }] });
  await flush();
  assert.equal(card._todoItems[0].summary, "B");

  card.setConfig({ grades_entity: "sensor.a_grades_count" });
  assert.equal(card._todoItems, null);
  requests[2].resolve({ items: [{ summary: "A2" }] });
  await flush();
  assert.equal(card._todoItems[0].summary, "A2");
});

test("same-student updates discard stale responses and report errors", async () => {
  const card = new Card();
  card._render = () => {};
  const requests = [];
  const states = { "sensor.a_grades_count": state(), "todo.a_homework": state() };
  const hass = {
    states,
    callWS: () => {
      const request = deferred();
      requests.push(request);
      return request.promise;
    },
  };
  card.setConfig({ grades_entity: "sensor.a_grades_count" });
  card.hass = hass;
  states["todo.a_homework"] = state("2", "2");
  card.hass = hass;
  requests[1].resolve({ items: [{ summary: "new" }] });
  await flush();
  requests[0].resolve({ items: [{ summary: "old" }] });
  await flush();
  assert.equal(card._todoItems[0].summary, "new");

  states["todo.a_homework"] = state("3", "3");
  card.hass = hass;
  requests[2].resolve({ items: "invalid" });
  await flush();
  assert.equal(card._todoItems, null);
  assert.equal(card._todoError, true);
  card._syncTodoItems();
  requests[3].resolve({ items: [] });
  await flush();
  assert.equal(card._todoError, false);
});

test("only the selected tab panel is rendered", () => {
  const card = new Card();
  const calls = [];
  for (const name of ["Grades", "Schedule", "Exams", "Homework", "Messages", "Attendance", "Log"]) {
    card[`_render${name}Panel`] = () => { calls.push(name); return name; };
  }
  card._hass = { states: {}, language: "en" };
  card._activeTab = "schedule";
  card._render();
  assert.deepEqual(calls, ["Schedule"]);
  assert.match(card.shadowRoot.innerHTML, /<div class="panel-body">Schedule<\/div>/);
});

test("schedule panel renders all-day events and additional classes", () => {
  const card = new Card();
  const nextLessonState = {
    attributes: {
      lessons: [
        {
          date: "2026-12-22",
          start_time: "",
          end_time: "",
          subject: "Zimowa przerwa świąteczna",
          is_all_day: true,
          event_kind: "vacation",
        },
        {
          date: "2026-12-22",
          start_time: "14:40",
          end_time: "15:25",
          subject: "Kółko szachowe",
          room: "105",
          teacher: "Teacher Two",
          is_extra: true,
          is_all_day: false,
          event_kind: "extra",
        },
      ],
    },
  };

  const enHtml = card._renderSchedulePanel(nextLessonState, "en");
  assert.match(enHtml, /class="row all-day"/);
  assert.match(enHtml, /All day/);
  assert.match(enHtml, /Holiday/);
  assert.match(enHtml, /class="row extra"/);
  assert.match(enHtml, /Additional/);
  assert.match(enHtml, /Kółko szachowe/);

  const plHtml = card._renderSchedulePanel(nextLessonState, "pl");
  assert.match(plHtml, /Cały dzień/);
  assert.match(plHtml, /Wolne/);
  assert.match(plHtml, /Dodatkowe/);

  const ukHtml = card._renderSchedulePanel(nextLessonState, "uk");
  assert.match(ukHtml, /Весь день/);
  assert.match(ukHtml, /Вихідний/);
  assert.match(ukHtml, /Додаткові/);

  const ruHtml = card._renderSchedulePanel(nextLessonState, "ru");
  assert.match(ruHtml, /Весь день/);
  assert.match(ruHtml, /Выходной/);
  assert.match(ruHtml, /Дополнительные/);
});
