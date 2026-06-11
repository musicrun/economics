import { clampIndex, filterQuestions } from "./src/filters.js";
import {
  buildAnswerExport,
  downloadText,
  loadAnswers,
  saveAnswers,
} from "./src/storage.js";
import { renderPracticeItem } from "./src/render.js";

const STORAGE_KEY = "economics-finals-practice-answers-v2";
const state = {
  questions: [],
  filtered: [],
  index: 0,
  answers: loadAnswers(localStorage, STORAGE_KEY),
  contextOpen: false,
  markschemeOpen: false,
};

const elements = {
  list: document.querySelector("#questionHost"),
  paper: document.querySelector("#paperFilter"),
  level: document.querySelector("#levelFilter"),
  topic: document.querySelector("#topicFilter"),
  focus: document.querySelector("#focusFilter"),
  marks: document.querySelector("#marksFilter"),
  year: document.querySelector("#yearFilter"),
  query: document.querySelector("#searchBox"),
  available: document.querySelector("#availableCount"),
  answered: document.querySelector("#answeredCount"),
  position: document.querySelector("#positionLabel"),
  previous: document.querySelector("#previousQuestion"),
  next: document.querySelector("#nextQuestion"),
  download: document.querySelector("#downloadAnswers"),
  clear: document.querySelector("#clearAnswers"),
};

function option(select, value, label = value) {
  const element = document.createElement("option");
  element.value = value;
  element.textContent = label;
  select.appendChild(element);
}

function populateFilters() {
  const values = (field) =>
    [...new Set(state.questions.flatMap((question) => question[field]))].sort();
  values("topics").forEach((value) => option(elements.topic, value));
  [
    "Economic growth 10-marker",
    "Laffer curve 2-marker",
    "Lorenz curve and calculation",
    "Microeconomics diagram",
    "Tax-focused",
  ].forEach((value) => option(elements.focus, value));
  [...new Set(state.questions.map((question) => question.year))]
    .sort((a, b) => b - a)
    .forEach((value) => option(elements.year, String(value)));
  [...new Set(state.questions.map((question) => question.marks))]
    .filter((value) => value != null)
    .sort((a, b) => a - b)
    .forEach((value) => option(elements.marks, String(value), `${value} marks`));
}

function filters() {
  return {
    paper: elements.paper.value,
    level: elements.level.value,
    topic: elements.topic.value,
    focus: elements.focus.value,
    marks: elements.marks.value,
    year: elements.year.value,
    query: elements.query.value,
  };
}

function applyFilters() {
  state.filtered = filterQuestions(state.questions, filters());
  state.index = 0;
  state.contextOpen = false;
  state.markschemeOpen = false;
  render();
}

function render() {
  state.index = clampIndex(state.index, state.filtered.length);
  elements.available.textContent = String(state.filtered.length);
  elements.answered.textContent = String(
    Object.values(state.answers).filter((answer) => answer.trim()).length,
  );
  elements.position.textContent = state.filtered.length
    ? `${state.index + 1} of ${state.filtered.length}`
    : "0 of 0";
  elements.previous.disabled = state.index === 0 || !state.filtered.length;
  elements.next.disabled =
    state.index >= state.filtered.length - 1 || !state.filtered.length;
  if (!state.filtered.length) {
    elements.list.replaceChildren();
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "No questions match these filters.";
    elements.list.appendChild(empty);
    return;
  }
  const item = state.filtered[state.index];
  renderPracticeItem(elements.list, item, state.answers[item.id] || "", {
    contextOpen: state.contextOpen,
    markschemeOpen: state.markschemeOpen,
    onAnswer(value) {
      if (value.trim()) state.answers[item.id] = value;
      else delete state.answers[item.id];
      saveAnswers(localStorage, STORAGE_KEY, state.answers);
      elements.answered.textContent = String(Object.keys(state.answers).length);
    },
    onToggleContext() {
      state.contextOpen = !state.contextOpen;
      render();
    },
    onToggleMarkscheme() {
      state.markschemeOpen = !state.markschemeOpen;
      render();
    },
  });
}

for (const control of [
  elements.paper,
  elements.level,
  elements.topic,
  elements.focus,
  elements.marks,
  elements.year,
]) {
  control.addEventListener("change", applyFilters);
}
elements.query.addEventListener("input", applyFilters);
elements.previous.addEventListener("click", () => {
  state.index -= 1;
  state.contextOpen = false;
  state.markschemeOpen = false;
  render();
});
elements.next.addEventListener("click", () => {
  state.index += 1;
  state.contextOpen = false;
  state.markschemeOpen = false;
  render();
});
elements.download.addEventListener("click", () => {
  downloadText(
    `economics-answers-${new Date().toISOString().slice(0, 10)}.md`,
    buildAnswerExport(state.questions, state.answers),
  );
});
elements.clear.addEventListener("click", () => {
  if (!confirm("Clear every locally saved answer?")) return;
  state.answers = {};
  saveAnswers(localStorage, STORAGE_KEY, state.answers);
  render();
});

try {
  const response = await fetch("./assets/questions.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  state.questions = await response.json();
  state.filtered = state.questions;
  populateFilters();
  render();
} catch (error) {
  elements.list.textContent = `Could not load the question set: ${error.message}`;
}
