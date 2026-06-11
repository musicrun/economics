export function loadAnswers(storage, key) {
  try {
    return JSON.parse(storage.getItem(key) || "{}");
  } catch {
    return {};
  }
}

export function saveAnswers(storage, key, answers) {
  storage.setItem(key, JSON.stringify(answers));
}

export function buildAnswerExport(questions, answers) {
  const sections = questions.map((question) => {
    const answer = (answers[question.id] || "").trim() || "_No answer written._";
    return [
      `## ${question.id} - ${question.questionLabel}`,
      `Source: ${question.year} ${question.session}, Paper ${question.paper}, ${question.level}`,
      `Topics: ${question.topics.join(", ")}`,
      `Marks: ${question.marks ?? "not detected"}`,
      "",
      "### My answer",
      answer,
      "",
    ].join("\n");
  });
  return [
    "# Economics Finals Practice Answers",
    "",
    `Exported: ${new Date().toISOString()}`,
    "",
    ...sections,
  ].join("\n");
}

export function downloadText(filename, content) {
  const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
