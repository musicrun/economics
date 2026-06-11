# Economics Past-Paper Practice Website Design

## Objective

Build a local practice website containing rendered Economics Paper 2 and Paper 3
questions from 2010-2025 that match the user's final-exam syllabus. Include both
HL and SL questions where relevant. Each answerable sub-question must be a
separate practice item with its own answer area.

## Source Material

- Source collection:
  `C:\Users\saifn\Downloads\Economics Past Papers`
- Papers: Paper 2 and Paper 3 only
- Years: 2010-2025
- Levels: HL and SL
- Language: English
- Include question papers and matching markschemes.
- Older-syllabus questions may be included when their assessed economics content
  fits the approved syllabus.

## Included Syllabus

### Microeconomics

- Introduction to economics
- Demand and supply
- PED, PES and YED
- Government intervention
- Price ceilings and price floors
- Indirect taxes and subsidies
- Direct provision and regulation
- Market failure
- Externalities, especially negative externalities
- Pigouvian taxes
- Public goods and common-access resources when relevant

### Macroeconomics

- Circular flow of income
- GDP, real GDP, GDP per capita and economic activity
- Business cycle
- Aggregate demand and aggregate supply
- Short-run and long-run economic growth
- PPC and LRAS economic-growth diagrams
- Consequences of economic growth
- Income inequality
- Lorenz curve and Gini coefficient
- Direct and indirect taxes
- Progressive, regressive and proportional taxes
- Laffer curve

## Teacher-Focus Collections

Questions receive one or more teacher-focus labels when applicable:

- Economic growth 10-marker
- Laffer curve 2-marker
- Lorenz curve and calculation
- Microeconomics diagram
- Tax-focused

When the archive has no Laffer question below five marks, the collection may
include a clearly labelled teacher-created supplementary question rather than
presenting generated material as an IB past-paper question.

These labels are available through a dedicated filter and are independent of
the broader topic filters.

## Extraction Model

### Question Boundaries

- Detect top-level question numbers and nested labels such as `(a)`, `(b)`,
  `(i)` and `(ii)`.
- Create one practice item for each answerable lowest-level sub-question.
- Never place multiple separately answerable sub-questions in one answer area.
- Reject an extraction when its boundary cannot be identified confidently.
- Preserve diagrams, tables, equations, mark allocations and command terms in
  the rendered crop.

### Shared Context

Shared introductory text, extracts, articles, graphs and tables are stored as a
separate rendered context asset.

- The context is hidden by default.
- A `Source material` button opens and closes it.
- Multiple sub-questions may reference the same context asset.
- Context is not duplicated inside every question crop.
- If a diagram or table is part of the actual sub-question rather than shared
  source material, it remains visible in that question's crop.

### Matching Rules

- Use whole-word and phrase matching rather than substring matching.
- Combine keyword matching with command terms, mark values and nearby context.
- Assign multiple syllabus topics where a question genuinely spans them.
- Exclude questions dominated by material outside the approved syllabus.
- Maintain an extraction report with included, excluded and uncertain matches.
- Uncertain matches are excluded from the final website until reviewed.

## Markscheme Model

- Match question papers to markschemes by year, session, time zone, level and
  paper.
- Connect each practice item to the corresponding question/sub-question
  markscheme entry.
- Keep the markscheme hidden until the user presses `View markscheme`.
- Preserve diagram requirements, calculation working and accepted alternatives.
- Clearly identify any item for which a matching markscheme could not be
  extracted.

## Website Experience

### Main Practice View

- Show exactly one practice item at a time.
- Place the rendered question and answer editor close enough to read and answer
  without switching pages.
- Provide Previous and Next controls.
- Display source metadata: year, session, paper, level, question identifier and
  marks.
- Save answers automatically in local browser storage.

### Filters

- Paper: Paper 2 or Paper 3
- Level: HL, SL or combined HL/SL
- Year and session
- Syllabus topic
- Marks
- Teacher-focus collection
- Search by visible question keywords and metadata

Changing a filter resets navigation to the first matching item.

### Actions

- `Source material`: toggle shared source/context
- `View markscheme`: toggle markscheme
- `Download answers`: export all answers with question identifiers and source
  metadata in a structured Markdown or JSON file
- `Clear answers`: require confirmation before deleting locally saved work

## Visual Direction

Use a restrained, modern exam-workbench design:

- Quiet neutral background with strong black text and a limited green/red accent
  system
- Dense but organized controls suitable for repeated study
- Original question render as the visual focus
- Minimal decoration and no marketing-style landing page
- Responsive desktop and mobile layouts
- Stable card, image and control dimensions to prevent layout shifts

## Performance

- Generate static compressed WebP or PNG crops ahead of time.
- Load only the current question and requested context/markscheme assets.
- Lazy-load non-current images.
- Keep the question manifest as compact structured data.
- Avoid rendering the complete question collection into the DOM.

## Verification

The completed build must pass:

1. Every included card has exactly one answerable sub-question.
2. No crop includes the start of the next question or sub-question.
3. Shared context opens on demand and is not always visible.
4. Representative formats from 2010-2013, 2014-2021 and 2022-2025 are visually
   inspected.
5. Paper, level, topic, marks and teacher-focus filters return coherent results.
6. Markscheme reveal points to the correct question and sub-question.
7. Answer persistence and export work after navigation and filtering.
8. Desktop and mobile browser screenshots show no overlap, clipping or blank
   rendered assets.

## Deliverables

- Local static website under
  `C:\Users\saifn\economics-finals-practice`
- Generated rendered question and context assets
- Structured question manifest
- Matching markscheme data/assets
- Extraction and QA report
- Running local server on a port other than 8765
