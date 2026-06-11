import test from "node:test";
import assert from "node:assert/strict";
import { clampIndex, filterQuestions } from "../src/filters.js";
import { buildAnswerExport } from "../src/storage.js";

const questions = [
  { id: "A", paper: 2, level: "HL", year: 2024, session: "May", marks: 10, topics: ["Economic growth"], teacherFocus: ["Economic growth 10-marker"], searchText: "Discuss economic growth", questionLabel: "1" },
  { id: "B", paper: 3, level: "HL", year: 2023, session: "November", marks: 2, topics: ["Tax systems and Laffer curve"], teacherFocus: ["Laffer curve 2-marker"], searchText: "Explain the Laffer curve", questionLabel: "2(a)" },
];

test("teacher focus filters questions", () => {
  const result = filterQuestions(questions, { paper: "all", level: "all", topic: "all", focus: "Laffer curve 2-marker", marks: "all", year: "all", query: "" });
  assert.deepEqual(result.map((item) => item.id), ["B"]);
});
test("index is clamped", () => {
  assert.equal(clampIndex(9, 2), 1);
  assert.equal(clampIndex(-1, 2), 0);
  assert.equal(clampIndex(3, 0), 0);
});
test("answer export contains metadata and answer", () => {
  const output = buildAnswerExport(questions, { A: "My answer" });
  assert.match(output, /Economic growth/);
  assert.match(output, /My answer/);
});
