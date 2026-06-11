function button(text, className) {
  const element = document.createElement("button");
  element.type = "button";
  element.className = className;
  element.textContent = text;
  return element;
}

export function renderPracticeItem(container, item, answer, handlers) {
  container.replaceChildren();
  const article = document.createElement("article");
  article.className = "question-card";

  const header = document.createElement("header");
  header.className = "question-header";
  const titleWrap = document.createElement("div");
  const kicker = document.createElement("span");
  kicker.className = "question-id";
  kicker.textContent = item.id;
  const title = document.createElement("h2");
  title.textContent = `Question ${item.questionLabel}`;
  titleWrap.append(kicker, title);
  const badges = document.createElement("div");
  badges.className = "badges";
  [
    `${item.year} ${item.session}`,
    `Paper ${item.paper}`,
    item.level,
    item.marks == null ? "marks unknown" : `${item.marks} marks`,
  ].forEach((text) => {
    const badge = document.createElement("span");
    badge.textContent = text;
    badges.appendChild(badge);
  });
  header.append(titleWrap, badges);

  const topicRow = document.createElement("div");
  topicRow.className = "topic-row";
  [...item.topics, ...item.teacherFocus].forEach((text) => {
    const tag = document.createElement("span");
    tag.textContent = text;
    if (item.teacherFocus.includes(text)) tag.className = "focus-tag";
    topicRow.appendChild(tag);
  });

  const workspace = document.createElement("div");
  workspace.className = "workspace";
  const questionPane = document.createElement("section");
  questionPane.className = "question-pane";
  const image = document.createElement("img");
  image.className = "question-image";
  image.src = item.questionImage;
  image.alt = `Rendered question ${item.questionLabel}`;
  questionPane.appendChild(image);

  const answerPane = document.createElement("section");
  answerPane.className = "answer-pane";
  const label = document.createElement("label");
  label.htmlFor = "answerBox";
  label.textContent = "Your answer";
  const textarea = document.createElement("textarea");
  textarea.id = "answerBox";
  textarea.spellcheck = false;
  textarea.value = answer;
  textarea.addEventListener("input", () => handlers.onAnswer(textarea.value));
  answerPane.append(label, textarea);
  workspace.append(questionPane, answerPane);

  const actions = document.createElement("div");
  actions.className = "card-actions";
  const sourceButton = button("Source material", "secondary");
  sourceButton.disabled = !item.contextImage;
  sourceButton.setAttribute("aria-expanded", String(handlers.contextOpen));
  sourceButton.addEventListener("click", handlers.onToggleContext);
  const msButton = button(
    handlers.markschemeOpen ? "Hide markscheme" : "View markscheme",
    "secondary",
  );
  msButton.setAttribute("aria-expanded", String(handlers.markschemeOpen));
  msButton.addEventListener("click", handlers.onToggleMarkscheme);
  actions.append(sourceButton, msButton);

  article.append(header, topicRow, workspace, actions);
  if (handlers.contextOpen && item.contextImage) {
    const context = document.createElement("section");
    context.className = "reveal-panel";
    const contextTitle = document.createElement("h3");
    contextTitle.textContent = "Source material";
    const contextImage = document.createElement("img");
    contextImage.className = "context-image";
    contextImage.src = item.contextImage;
    contextImage.alt = `Source material for question ${item.questionLabel}`;
    context.append(contextTitle, contextImage);
    article.appendChild(context);
  }
  if (handlers.markschemeOpen) {
    const panel = document.createElement("section");
    panel.className = "reveal-panel markscheme-panel";
    const msTitle = document.createElement("h3");
    msTitle.textContent = "Markscheme";
    const pre = document.createElement("pre");
    pre.textContent = item.markscheme;
    panel.append(msTitle, pre);
    article.appendChild(panel);
  }
  container.appendChild(article);
}
