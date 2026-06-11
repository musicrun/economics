export function filterQuestions(questions, filters) {
  const query = (filters.query || "").trim().toLowerCase();
  return questions.filter((question) => {
    const searchable = [
      question.searchText,
      question.questionLabel,
      question.year,
      question.session,
      ...question.topics,
      ...question.teacherFocus,
    ]
      .join(" ")
      .toLowerCase();
    return (
      (filters.paper === "all" ||
        String(question.paper) === filters.paper) &&
      (filters.level === "all" || question.level === filters.level) &&
      (filters.topic === "all" || question.topics.includes(filters.topic)) &&
      (filters.focus === "all" ||
        question.teacherFocus.includes(filters.focus)) &&
      (filters.marks === "all" || String(question.marks) === filters.marks) &&
      (filters.year === "all" || String(question.year) === filters.year) &&
      (!query || searchable.includes(query))
    );
  });
}

export function clampIndex(index, total) {
  if (total <= 0) return 0;
  return Math.min(Math.max(index, 0), total - 1);
}
