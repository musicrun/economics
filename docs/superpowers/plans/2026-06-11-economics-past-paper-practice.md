# Economics Past-Paper Practice Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local static website containing individually rendered Economics Paper 2 and Paper 3 sub-questions from 2010-2025 that match the approved microeconomics and macroeconomics syllabus, with on-demand source material, matching markschemes, filters, saved answers and exports.

**Architecture:** A Python extraction pipeline reads the existing Economics PDF manifest, pairs question papers with markschemes, detects question/sub-question boundaries, classifies syllabus matches, and renders static image assets plus a compact JSON manifest. A dependency-free HTML/CSS/JavaScript application loads that manifest, mounts one question at a time, and persists answers in browser storage. Extraction and UI behavior are covered by built-in Python `unittest` and Node `node:test`, followed by visual browser QA.

**Tech Stack:** Python 3, PyMuPDF (`fitz`), Pillow, standard-library `unittest`, HTML5, CSS, vanilla JavaScript, Node built-in test runner, local Python HTTP server.

---

## File Structure

Create the following focused units:

```text
economics-finals-practice/
  index.html                         # Static application shell
  styles.css                         # Responsive exam-workbench styling
  app.js                             # Browser bootstrap and event wiring
  src/
    filters.js                       # Pure filtering/search/navigation helpers
    storage.js                       # Answer persistence and export helpers
    render.js                        # DOM rendering for current practice item
  assets/
    questions.json                   # Generated question manifest
    extraction-report.json           # Generated inclusion/exclusion statistics
    question-images/                 # Rendered question-only assets
    context-images/                  # Shared article/table/graph assets
  scripts/
    models.py                        # Typed extraction records and serialization
    source_catalog.py                # CSV ingestion and QP/MS pairing
    taxonomy.py                      # Syllabus and teacher-focus matching rules
    boundaries.py                    # Question/sub-question boundary detection
    markschemes.py                   # Markscheme section extraction
    renderer.py                      # PDF-region rendering and image composition
    build_dataset.py                 # End-to-end dataset orchestration CLI
  tests/
    fixtures/                        # Small synthetic PDF/text fixtures
    test_source_catalog.py
    test_taxonomy.py
    test_boundaries.py
    test_markschemes.py
    test_dataset_contract.py
    frontend.test.mjs
  docs/
    qa-report.md                     # Counts, uncertain exclusions and visual checks
```

`assets/` is generated output. The source of truth is the pipeline under
`scripts/` and the source manifest at
`C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv`.

### Task 1: Initialize the Project and Dataset Contract

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\.gitignore`
- Create: `C:\Users\saifn\economics-finals-practice\scripts\__init__.py`
- Create: `C:\Users\saifn\economics-finals-practice\scripts\models.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\__init__.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\test_dataset_contract.py`

- [ ] **Step 1: Initialize a local Git repository**

Run:

```powershell
git -C "C:\Users\saifn\economics-finals-practice" init
```

Expected: Git reports an initialized repository.

- [ ] **Step 2: Write the failing manifest contract test**

Create `tests\test_dataset_contract.py`:

```python
import json
import unittest
from pathlib import Path

from scripts.models import PracticeItem


class DatasetContractTests(unittest.TestCase):
    def test_practice_item_serializes_required_fields(self):
        item = PracticeItem(
            id="ECO-0001",
            paper=2,
            source_level="HL",
            year=2024,
            session="May",
            source_id="2024-may-p2-hl-tz1-q1",
            question_label="1(a)(i)",
            marks=2,
            topics=["Taxation"],
            teacher_focus=["Tax-focused"],
            question_image="assets/question-images/ECO-0001.webp",
            context_image="assets/context-images/context-001.webp",
            search_text="Calculate the indirect tax per unit.",
            markscheme="Award [1] for...",
        )
        payload = item.to_dict()
        self.assertEqual(payload["questionLabel"], "1(a)(i)")
        self.assertEqual(payload["paper"], 2)
        self.assertEqual(payload["topics"], ["Taxation"])
        self.assertIn("questionImage", payload)

    def test_generated_manifest_has_unique_ids(self):
        path = Path("assets/questions.json")
        if not path.exists():
            self.skipTest("dataset has not been generated yet")
        items = json.loads(path.read_text(encoding="utf-8"))
        ids = [item["id"] for item in items]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run the test and verify it fails**

Run:

```powershell
cd "C:\Users\saifn\economics-finals-practice"
python -m unittest tests.test_dataset_contract -v
```

Expected: FAIL with `ModuleNotFoundError` or missing `PracticeItem`.

- [ ] **Step 4: Implement the immutable dataset record**

Create `scripts\models.py`:

```python
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PracticeItem:
    id: str
    paper: int
    source_level: str
    year: int
    session: str
    source_id: str
    question_label: str
    marks: int | None
    topics: list[str]
    teacher_focus: list[str]
    question_image: str
    context_image: str | None
    search_text: str
    markscheme: str

    def to_dict(self) -> dict:
        raw = asdict(self)
        return {
            "id": raw["id"],
            "paper": raw["paper"],
            "level": raw["source_level"],
            "year": raw["year"],
            "session": raw["session"],
            "sourceId": raw["source_id"],
            "questionLabel": raw["question_label"],
            "marks": raw["marks"],
            "topics": raw["topics"],
            "teacherFocus": raw["teacher_focus"],
            "questionImage": raw["question_image"],
            "contextImage": raw["context_image"],
            "searchText": raw["search_text"],
            "markscheme": raw["markscheme"],
        }
```

Create `.gitignore`:

```gitignore
__pycache__/
*.pyc
.superpowers/
tmp/
```

Create empty package markers at `scripts\__init__.py` and `tests\__init__.py`.

- [ ] **Step 5: Run the contract test**

Run:

```powershell
python -m unittest tests.test_dataset_contract -v
```

Expected: PASS, with the generated-manifest test skipped.

- [ ] **Step 6: Commit**

```powershell
git add .gitignore scripts tests
git commit -m "chore: define economics practice dataset contract"
```

### Task 2: Build the Source Catalog and QP/Markscheme Pairing

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\scripts\source_catalog.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\test_source_catalog.py`

- [ ] **Step 1: Write failing source-pairing tests**

Create `tests\test_source_catalog.py`:

```python
import unittest

from scripts.source_catalog import normalize_variant, pair_sources


class SourceCatalogTests(unittest.TestCase):
    def test_normalize_variant_preserves_timezone_and_level(self):
        name = "Economics_paper_2_TZ2_HL_markscheme.pdf"
        self.assertEqual(normalize_variant(name), "paper-2-tz2-hl")

    def test_pair_sources_matches_question_and_markscheme(self):
        rows = [
            {
                "paper": "2",
                "year": "2024",
                "session": "May",
                "type": "Question paper",
                "level": "HLSL",
                "filename": "Economics_paper_2__TZ1_HLSL.pdf",
                "output_path": r"C:\qp.pdf",
            },
            {
                "paper": "2",
                "year": "2024",
                "session": "May",
                "type": "Markscheme",
                "level": "HLSL",
                "filename": "Economics_paper_2__TZ1_HLSL_markscheme.pdf",
                "output_path": r"C:\ms.pdf",
            },
        ]
        pairs = pair_sources(rows)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].question_path, r"C:\qp.pdf")
        self.assertEqual(pairs[0].markscheme_path, r"C:\ms.pdf")
```

- [ ] **Step 2: Verify the tests fail**

Run:

```powershell
python -m unittest tests.test_source_catalog -v
```

Expected: FAIL because `source_catalog` does not exist.

- [ ] **Step 3: Implement catalog loading and deterministic pairing**

Create `scripts\source_catalog.py` with:

```python
import csv
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourcePair:
    paper: int
    year: int
    session: str
    level: str
    variant: str
    question_path: str
    markscheme_path: str | None


def normalize_variant(filename: str) -> str:
    low = filename.lower().replace("_markscheme", "")
    paper = re.search(r"paper_*(\d)", low)
    timezone = re.search(r"tz(\d)", low)
    level = "hlsl" if "hlsl" in low else "hl" if "_hl" in low else "sl"
    bits = [f"paper-{paper.group(1)}"]
    if timezone:
        bits.append(f"tz{timezone.group(1)}")
    bits.append(level)
    return "-".join(bits)


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def pair_sources(rows: list[dict[str, str]]) -> list[SourcePair]:
    grouped: dict[tuple, dict[str, dict[str, str]]] = {}
    for row in rows:
        key = (
            int(row["paper"]),
            int(row["year"]),
            row["session"],
            row["level"],
            normalize_variant(row["filename"]),
        )
        grouped.setdefault(key, {})[row["type"]] = row

    pairs = []
    for (paper, year, session, level, variant), group in sorted(grouped.items()):
        qp = group.get("Question paper")
        if not qp:
            continue
        ms = group.get("Markscheme")
        pairs.append(
            SourcePair(
                paper=paper,
                year=year,
                session=session,
                level=level,
                variant=variant,
                question_path=qp["output_path"],
                markscheme_path=ms["output_path"] if ms else None,
            )
        )
    return pairs
```

- [ ] **Step 4: Run source catalog tests**

Run:

```powershell
python -m unittest tests.test_source_catalog -v
```

Expected: both tests PASS.

- [ ] **Step 5: Add a real-manifest smoke test**

Append:

```python
from pathlib import Path
from scripts.source_catalog import read_manifest

    def test_real_manifest_contains_paper_2_and_3_pairs(self):
        rows = read_manifest(
            Path(r"C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv")
        )
        pairs = pair_sources(rows)
        self.assertTrue(any(pair.paper == 2 for pair in pairs))
        self.assertTrue(any(pair.paper == 3 for pair in pairs))
        self.assertTrue(all(pair.paper in (2, 3) for pair in pairs))
```

Run:

```powershell
python -m unittest tests.test_source_catalog -v
```

Expected: all tests PASS.

- [ ] **Step 6: Commit**

```powershell
git add scripts/source_catalog.py tests/test_source_catalog.py
git commit -m "feat: pair economics question papers and markschemes"
```

### Task 3: Implement the Syllabus and Teacher-Focus Taxonomy

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\scripts\taxonomy.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\test_taxonomy.py`

- [ ] **Step 1: Write failing whole-word and focus-label tests**

Create `tests\test_taxonomy.py`:

```python
import unittest

from scripts.taxonomy import classify_question


class TaxonomyTests(unittest.TestCase):
    def test_laffer_two_marker_gets_teacher_focus(self):
        result = classify_question(
            "With reference to a Laffer curve, explain why tax revenue may fall.",
            marks=2,
        )
        self.assertIn("Tax systems and Laffer curve", result.topics)
        self.assertIn("Laffer curve 2-marker", result.teacher_focus)

    def test_growth_ten_marker_gets_teacher_focus(self):
        result = classify_question(
            "Discuss the consequences of long-run economic growth.",
            marks=10,
        )
        self.assertIn("Economic growth", result.topics)
        self.assertIn("Economic growth 10-marker", result.teacher_focus)

    def test_tax_does_not_match_unrelated_substring(self):
        result = classify_question("State two characteristics of a public good.", marks=2)
        self.assertNotIn("Tax-focused", result.teacher_focus)

    def test_out_of_scope_question_is_rejected(self):
        result = classify_question(
            "Explain how a central bank may change the exchange rate.",
            marks=4,
        )
        self.assertFalse(result.in_scope)
```

- [ ] **Step 2: Verify taxonomy tests fail**

Run:

```powershell
python -m unittest tests.test_taxonomy -v
```

Expected: FAIL because `taxonomy` does not exist.

- [ ] **Step 3: Implement phrase-based multi-label classification**

Create `scripts\taxonomy.py` with a frozen `Classification` dataclass and explicit
topic phrase dictionaries. Include these canonical labels:

```python
TOPIC_PHRASES = {
    "Introduction, demand and supply": (
        "scarcity", "opportunity cost", "demand", "supply",
        "equilibrium price", "consumer surplus", "producer surplus",
    ),
    "Elasticities": (
        "price elasticity of demand", "ped", "price elasticity of supply",
        "pes", "income elasticity of demand", "yed",
    ),
    "Government intervention": (
        "price ceiling", "maximum price", "price floor", "minimum price",
        "subsidy", "direct provision", "regulation",
    ),
    "Market failure and externalities": (
        "market failure", "external cost", "external benefit",
        "negative externality", "positive externality", "pigouvian",
        "social cost", "social benefit",
    ),
    "Public goods and common-access resources": (
        "public good", "free rider", "common access resource",
        "non-rivalrous", "non-excludable",
    ),
    "GDP, circular flow and business cycle": (
        "circular flow", "gross domestic product", "real gdp",
        "gdp per capita", "business cycle", "economic activity",
    ),
    "Aggregate demand and aggregate supply": (
        "aggregate demand", "aggregate supply", "short-run aggregate supply",
        "long-run aggregate supply", "ad/as", "sras", "lras",
    ),
    "Economic growth": (
        "economic growth", "long-run growth", "short-run growth",
        "production possibilities curve", "production possibility curve",
        "potential output", "lras",
    ),
    "Income inequality, Lorenz and Gini": (
        "income inequality", "lorenz curve", "gini coefficient",
        "gini index", "income distribution",
    ),
    "Tax systems and Laffer curve": (
        "direct tax", "indirect tax", "progressive tax", "regressive tax",
        "proportional tax", "laffer curve", "tax revenue", "taxation",
        "excise tax", "pigouvian tax",
    ),
}
```

Use regex phrase boundaries:

```python
def phrase_present(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None
```

Assign teacher-focus labels exactly:

```python
if "Economic growth" in topics and marks == 10:
    focus.append("Economic growth 10-marker")
if phrase_present(text, "laffer curve") and marks == 2:
    focus.append("Laffer curve 2-marker")
if any(phrase_present(text, p) for p in ("lorenz curve", "gini coefficient", "gini index")):
    focus.append("Lorenz curve and calculation")
if any(phrase_present(text, p) for p in ("draw a diagram", "using a diagram", "with the aid of a diagram")) and any(
    topic in topics for topic in (
        "Introduction, demand and supply",
        "Elasticities",
        "Government intervention",
        "Market failure and externalities",
    )
):
    focus.append("Microeconomics diagram")
if "Tax systems and Laffer curve" in topics or phrase_present(text, "indirect tax"):
    focus.append("Tax-focused")
```

Return `in_scope=bool(topics)`.

- [ ] **Step 4: Run taxonomy tests**

Run:

```powershell
python -m unittest tests.test_taxonomy -v
```

Expected: all tests PASS.

- [ ] **Step 5: Commit**

```powershell
git add scripts/taxonomy.py tests/test_taxonomy.py
git commit -m "feat: classify economics syllabus and teacher-focus questions"
```

### Task 4: Detect Questions, Sub-questions and Shared Context

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\scripts\boundaries.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\test_boundaries.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\fixtures\boundary_lines.json`

- [ ] **Step 1: Create a compact line-layout fixture**

Create `tests\fixtures\boundary_lines.json`:

```json
[
  {"page": 0, "x0": 42, "y0": 100, "x1": 55, "y1": 115, "text": "1."},
  {"page": 0, "x0": 70, "y0": 100, "x1": 500, "y1": 115, "text": "Study the extract about a tax on fuel."},
  {"page": 0, "x0": 70, "y0": 180, "x1": 88, "y1": 195, "text": "(a)"},
  {"page": 0, "x0": 100, "y0": 180, "x1": 500, "y1": 195, "text": "Define indirect tax. [2]"},
  {"page": 0, "x0": 70, "y0": 240, "x1": 88, "y1": 255, "text": "(b)"},
  {"page": 0, "x0": 100, "y0": 240, "x1": 500, "y1": 255, "text": "Using a diagram, explain the effect of the tax. [4]"},
  {"page": 0, "x0": 42, "y0": 330, "x1": 55, "y1": 345, "text": "2."}
]
```

- [ ] **Step 2: Write failing boundary tests**

Create `tests\test_boundaries.py`:

```python
import json
import unittest
from pathlib import Path

from scripts.boundaries import split_question


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        path = Path("tests/fixtures/boundary_lines.json")
        self.lines = json.loads(path.read_text(encoding="utf-8"))

    def test_splits_each_answerable_subquestion(self):
        result = split_question(self.lines, question_number=1)
        self.assertEqual([item.label for item in result.items], ["1(a)", "1(b)"])

    def test_shared_intro_becomes_context(self):
        result = split_question(self.lines, question_number=1)
        self.assertIn("Study the extract", result.context_text)
        self.assertNotIn("Define indirect tax", result.context_text)

    def test_part_crop_ends_before_next_part(self):
        result = split_question(self.lines, question_number=1)
        self.assertLess(result.items[0].region.y1, result.items[1].region.y0)
```

- [ ] **Step 3: Verify the boundary tests fail**

Run:

```powershell
python -m unittest tests.test_boundaries -v
```

Expected: FAIL because `boundaries` does not exist.

- [ ] **Step 4: Implement layout records and boundary parsing**

Create `scripts\boundaries.py` with:

```python
from dataclasses import dataclass
import re


PART_RE = re.compile(r"^\(([a-z])\)$", re.I)
ROMAN_RE = re.compile(r"^\(([ivx]+)\)$", re.I)


@dataclass(frozen=True)
class Region:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float


@dataclass(frozen=True)
class QuestionPart:
    label: str
    text: str
    region: Region


@dataclass(frozen=True)
class SplitResult:
    context_text: str
    context_regions: list[Region]
    items: list[QuestionPart]
    confidence: float
```

Implement `split_question()` using these rules:

1. Restrict lines to the selected top-level question.
2. Detect alphabetic parts at the question indentation.
3. Detect roman parts only when nested under the current alphabetic part.
4. The lowest-level detected labels become answerable items.
5. Text before the first answerable label is context.
6. End each item four PDF points before the next answerable label.
7. Return confidence `1.0` for clear ordered labels, `0.5` for a single
   unsplit question, and `0.0` for duplicate/out-of-order labels.

- [ ] **Step 5: Run boundary tests**

Run:

```powershell
python -m unittest tests.test_boundaries -v
```

Expected: all tests PASS.

- [ ] **Step 6: Add real-PDF format probes**

Add tests that open one paper from each format era and assert that at least one
top-level question and one sub-question boundary are detected:

```python
REAL_PDFS = [
    Path(r"C:\Users\saifn\Downloads\Economics Past Papers\Paper 2\2012 - May\Economics_paper_2_TZ1_HL.pdf"),
    Path(r"C:\Users\saifn\Downloads\Economics Past Papers\Paper 2\2018 - May\Economics_paper_2__HL.pdf"),
    Path(r"C:\Users\saifn\Downloads\Economics Past Papers\Paper 3\2024 - May\Economics_paper_3__HL.pdf"),
]
```

The probe must use a helper `extract_lines(page)` in `boundaries.py` and assert
that no detected region has negative height or crosses into the next top-level
question.

Run:

```powershell
python -m unittest tests.test_boundaries -v
```

Expected: fixture and real-PDF probes PASS.

- [ ] **Step 7: Commit**

```powershell
git add scripts/boundaries.py tests/test_boundaries.py tests/fixtures
git commit -m "feat: split economics questions from shared context"
```

### Task 5: Extract Matching Markscheme Sections

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\scripts\markschemes.py`
- Create: `C:\Users\saifn\economics-finals-practice\tests\test_markschemes.py`

- [ ] **Step 1: Write failing nested markscheme tests**

Create `tests\test_markschemes.py`:

```python
import unittest

from scripts.markschemes import split_markscheme


class MarkschemeTests(unittest.TestCase):
    def test_extracts_requested_nested_part(self):
        text = """
        1. (a) Award [1] for a correct definition.
        (b) (i) Award [2] for calculation and units.
        (ii) Award [4] for an accurately labelled diagram.
        2. Award [2] for...
        """
        sections = split_markscheme(text)
        self.assertIn("calculation and units", sections["1(b)(i)"])
        self.assertNotIn("accurately labelled", sections["1(b)(i)"])

    def test_missing_part_returns_empty_string(self):
        sections = split_markscheme("1. (a) Award [2].")
        self.assertEqual(sections.get("1(b)", ""), "")
```

- [ ] **Step 2: Verify markscheme tests fail**

Run:

```powershell
python -m unittest tests.test_markschemes -v
```

Expected: FAIL because `markschemes` does not exist.

- [ ] **Step 3: Implement hierarchical markscheme parsing**

Implement `split_markscheme(text: str) -> dict[str, str]` in
`scripts\markschemes.py`.

The parser must:

- Track the latest top-level number.
- Track the latest alphabetic part.
- Treat roman labels as nested under the current alphabetic part.
- Close a section at the next label of the same or higher level.
- Normalize repeated blank lines.
- Cap each serialized section at 5000 characters without removing mark values.

Add:

```python
def extract_pdf_text(path: str) -> str:
    import fitz
    with fitz.open(path) as document:
        return "\n".join(page.get_text("text") for page in document)
```

- [ ] **Step 4: Run markscheme tests**

Run:

```powershell
python -m unittest tests.test_markschemes -v
```

Expected: all tests PASS.

- [ ] **Step 5: Add a real markscheme smoke test**

Use one paired Paper 2 and one paired Paper 3 markscheme. Assert:

- At least one numbered section is extracted.
- Each value is non-empty.
- No section contains the beginning of the next top-level question.

Run:

```powershell
python -m unittest tests.test_markschemes -v
```

Expected: all tests PASS.

- [ ] **Step 6: Commit**

```powershell
git add scripts/markschemes.py tests/test_markschemes.py
git commit -m "feat: match nested economics markscheme entries"
```

### Task 6: Render Assets and Build the Complete Dataset

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\scripts\renderer.py`
- Create: `C:\Users\saifn\economics-finals-practice\scripts\build_dataset.py`
- Modify: `C:\Users\saifn\economics-finals-practice\tests\test_dataset_contract.py`
- Generate: `C:\Users\saifn\economics-finals-practice\assets\questions.json`
- Generate: `C:\Users\saifn\economics-finals-practice\assets\extraction-report.json`
- Generate: `C:\Users\saifn\economics-finals-practice\assets\question-images\*.webp`
- Generate: `C:\Users\saifn\economics-finals-practice\assets\context-images\*.webp`

- [ ] **Step 1: Extend the dataset contract tests**

Add to `tests\test_dataset_contract.py`:

```python
    def test_every_generated_item_has_existing_question_image(self):
        path = Path("assets/questions.json")
        items = json.loads(path.read_text(encoding="utf-8"))
        self.assertGreater(len(items), 0)
        for item in items:
            self.assertTrue(Path(item["questionImage"]).exists(), item["id"])
            if item["contextImage"]:
                self.assertTrue(Path(item["contextImage"]).exists(), item["id"])

    def test_each_item_has_one_question_label_and_syllabus_topic(self):
        items = json.loads(Path("assets/questions.json").read_text(encoding="utf-8"))
        for item in items:
            self.assertRegex(item["questionLabel"], r"^\d+")
            self.assertGreater(len(item["topics"]), 0)
            self.assertNotIn("\n", item["questionLabel"])
```

- [ ] **Step 2: Run the contract tests before generation**

Run:

```powershell
python -m unittest tests.test_dataset_contract -v
```

Expected: FAIL because `assets/questions.json` does not exist.

- [ ] **Step 3: Implement the image renderer**

Create `scripts\renderer.py` with:

```python
from pathlib import Path
import fitz
from PIL import Image


def render_region(
    pdf_path: str,
    page_number: int,
    rect: tuple[float, float, float, float],
    output_path: Path,
    scale: float = 2.0,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(pdf_path) as document:
        page = document[page_number]
        clip = fitz.Rect(rect) & page.rect
        pixmap = page.get_pixmap(
            matrix=fitz.Matrix(scale, scale),
            clip=clip,
            alpha=False,
        )
        png_path = output_path.with_suffix(".png")
        pixmap.save(png_path)
    with Image.open(png_path) as image:
        image.save(output_path, "WEBP", quality=88, method=6)
    png_path.unlink()
```

Add `combine_regions()` for multi-page items. It must place rendered segments on
a white canvas with a 16-pixel separator and must not resize the source
segments.

- [ ] **Step 4: Implement dataset orchestration**

Create `scripts\build_dataset.py` with CLI arguments:

```text
--manifest <path>
--output <project assets directory>
--review-threshold 0.75
--limit <optional integer for smoke builds>
```

The orchestration sequence must be:

1. Read and pair source files.
2. Extract PDF lines and top-level question regions.
3. Split each question into context and lowest-level answerable parts.
4. Parse marks from the part text using `\[(\d+)\]`.
5. Classify the combination of shared context plus part text.
6. Exclude `in_scope=False`.
7. Exclude confidence below `--review-threshold`.
8. Render one question image per included item.
9. Render one reusable context image per shared context.
10. Attach the exact nested markscheme when available.
11. Serialize sorted `PracticeItem.to_dict()` records.
12. Write report counts for:
    `papers_scanned`, `questions_detected`, `parts_detected`,
    `included`, `out_of_scope`, `low_confidence`, `missing_markscheme`,
    `by_topic`, `by_teacher_focus`, `by_paper`, and `by_level`.

Use deterministic IDs:

```python
digest = hashlib.sha1(
    f"{source_id}|{question_label}|{search_text}".encode("utf-8")
).hexdigest()[:10]
item_id = f"ECO-{digest.upper()}"
```

- [ ] **Step 5: Run a five-paper smoke build**

Run:

```powershell
python scripts/build_dataset.py `
  --manifest "C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv" `
  --output "assets" `
  --limit 5
```

Expected:

- `assets/questions.json` exists.
- At least one question image exists.
- `assets/extraction-report.json` contains non-zero `papers_scanned`.
- No stack trace.

- [ ] **Step 6: Run all Python tests**

Run:

```powershell
python -m unittest discover -s tests -v
```

Expected: all tests PASS.

- [ ] **Step 7: Run the full extraction**

Run:

```powershell
python scripts/build_dataset.py `
  --manifest "C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv" `
  --output "assets"
```

Expected:

- All 94 question papers are considered.
- `questions.json` contains only Paper 2/3 items.
- Every item has at least one approved syllabus topic.
- The report contains teacher-focus counts.

- [ ] **Step 8: Audit likely false positives**

Run a Python report that prints:

- Every included item with no marks.
- Every included item whose `searchText` contains monetary policy,
  exchange rates, trade protection, unemployment or inflation but no approved
  topic phrase.
- Every item with more than four topic labels.
- Every teacher-focus item grouped by focus label.

Review the output and tighten `taxonomy.py` or boundary rules rather than
manually deleting generated records.

- [ ] **Step 9: Rebuild and rerun tests after rule changes**

Run:

```powershell
python scripts/build_dataset.py `
  --manifest "C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv" `
  --output "assets"
python -m unittest discover -s tests -v
```

Expected: full build completes and all tests PASS.

- [ ] **Step 10: Commit**

```powershell
git add scripts assets tests/test_dataset_contract.py
git commit -m "feat: generate syllabus-matched economics question assets"
```

### Task 7: Build the One-Question Practice Application

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\index.html`
- Create: `C:\Users\saifn\economics-finals-practice\styles.css`
- Create: `C:\Users\saifn\economics-finals-practice\app.js`
- Create: `C:\Users\saifn\economics-finals-practice\src\filters.js`
- Create: `C:\Users\saifn\economics-finals-practice\src\storage.js`
- Create: `C:\Users\saifn\economics-finals-practice\src\render.js`
- Create: `C:\Users\saifn\economics-finals-practice\tests\frontend.test.mjs`

- [ ] **Step 1: Write failing pure frontend tests**

Create `tests\frontend.test.mjs`:

```javascript
import test from "node:test";
import assert from "node:assert/strict";
import { filterQuestions, clampIndex } from "../src/filters.js";
import { buildAnswerExport } from "../src/storage.js";

const questions = [
  {
    id: "A",
    paper: 2,
    level: "HL",
    year: 2024,
    session: "May",
    marks: 10,
    topics: ["Economic growth"],
    teacherFocus: ["Economic growth 10-marker"],
    searchText: "Discuss economic growth",
  },
  {
    id: "B",
    paper: 3,
    level: "HL",
    year: 2023,
    session: "November",
    marks: 2,
    topics: ["Tax systems and Laffer curve"],
    teacherFocus: ["Laffer curve 2-marker"],
    searchText: "Explain the Laffer curve",
  },
];

test("teacher-focus filter returns only matching questions", () => {
  const result = filterQuestions(questions, {
    paper: "all",
    level: "all",
    topic: "all",
    focus: "Laffer curve 2-marker",
    marks: "all",
    year: "all",
    query: "",
  });
  assert.deepEqual(result.map((item) => item.id), ["B"]);
});

test("clampIndex keeps navigation inside the result set", () => {
  assert.equal(clampIndex(9, 2), 1);
  assert.equal(clampIndex(-1, 2), 0);
  assert.equal(clampIndex(3, 0), 0);
});

test("answer export includes question metadata and answer", () => {
  const output = buildAnswerExport(questions, { A: "My answer" });
  assert.match(output, /Economic growth/);
  assert.match(output, /My answer/);
});
```

- [ ] **Step 2: Verify frontend tests fail**

Run:

```powershell
node --test tests/frontend.test.mjs
```

Expected: FAIL because the source modules do not exist.

- [ ] **Step 3: Implement pure filter and storage modules**

Create `src\filters.js` exporting:

```javascript
export function filterQuestions(questions, filters) {
  const query = filters.query.trim().toLowerCase();
  return questions.filter((question) => {
    const matchesPaper =
      filters.paper === "all" || String(question.paper) === filters.paper;
    const matchesLevel =
      filters.level === "all" || question.level === filters.level;
    const matchesTopic =
      filters.topic === "all" || question.topics.includes(filters.topic);
    const matchesFocus =
      filters.focus === "all" ||
      question.teacherFocus.includes(filters.focus);
    const matchesMarks =
      filters.marks === "all" || String(question.marks) === filters.marks;
    const matchesYear =
      filters.year === "all" || String(question.year) === filters.year;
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
      matchesPaper &&
      matchesLevel &&
      matchesTopic &&
      matchesFocus &&
      matchesMarks &&
      matchesYear &&
      (!query || searchable.includes(query))
    );
  });
}

export function clampIndex(index, total) {
  if (total <= 0) return 0;
  return Math.min(Math.max(index, 0), total - 1);
}
```

Create `src\storage.js` with:

- `loadAnswers(storage, key)`
- `saveAnswers(storage, key, answers)`
- `buildAnswerExport(questions, answers)`
- `downloadText(filename, content)`

The export format must include ID, source metadata, topics, focus labels,
question label and the user's answer. It must not embed copyrighted question
image bytes.

- [ ] **Step 4: Run frontend tests**

Run:

```powershell
node --test tests/frontend.test.mjs
```

Expected: all tests PASS.

- [ ] **Step 5: Build the semantic HTML shell**

Create `index.html` with:

- Sticky filter sidebar
- Available and answered counters
- One-question navigation bar
- `<main>` containing one question workspace
- Question metadata row
- Rendered question `<img>`
- Hidden context `<section>`
- Answer `<textarea>`
- Hidden markscheme `<pre>`
- Source, markscheme, download and clear buttons
- ES module entry `<script type="module" src="./app.js"></script>`

Use accessible labels and `aria-expanded` on both reveal buttons.

- [ ] **Step 6: Implement the renderer**

Create `src\render.js` exporting:

```javascript
export function renderPracticeItem(container, item, answer, handlers) {
  // Build DOM with document.createElement.
  // Mount exactly one article.
  // Set question image immediately.
  // Set context image only when handlers/context state requests it.
  // Keep markscheme hidden until toggled.
}
```

Do not use `innerHTML` for question metadata, answers or markscheme content.
Use `textContent` and element attributes.

- [ ] **Step 7: Implement application state and event wiring**

Create `app.js` that:

1. Fetches `assets/questions.json`.
2. Populates filter options from manifest values.
3. Maintains `currentIndex`, `answers`, `contextOpen` and `markschemeOpen`.
4. Resets `currentIndex=0` when filters change.
5. Mounts exactly one item through `renderPracticeItem`.
6. Saves textarea input under
   `economics-finals-practice-answers-v1`.
7. Downloads a Markdown answer export.
8. Requires `confirm()` before clearing saved answers.
9. Displays a recoverable error panel if the manifest cannot load.

- [ ] **Step 8: Implement the restrained workbench styling**

Create `styles.css` using:

- Sidebar width constrained between 280 and 340 pixels
- Main workspace maximum width around 1100 pixels
- Neutral off-white background, dark ink, restrained green accent and red focus
  label
- Card radius no greater than 8 pixels
- Stable navigation button dimensions
- `object-fit: contain` question/context images
- Desktop two-column question/answer layout when width permits
- Single-column layout below 900 pixels
- No nested decorative cards, gradients, or oversized hero section
- Visible focus indicators and sufficient contrast

- [ ] **Step 9: Run static and frontend tests**

Run:

```powershell
node --check app.js
node --check src/filters.js
node --check src/storage.js
node --check src/render.js
node --test tests/frontend.test.mjs
```

Expected: syntax checks and all tests PASS.

- [ ] **Step 10: Commit**

```powershell
git add index.html styles.css app.js src tests/frontend.test.mjs
git commit -m "feat: add economics question practice interface"
```

### Task 8: Perform End-to-End QA and Deliver the Running Site

**Files:**
- Create: `C:\Users\saifn\economics-finals-practice\docs\qa-report.md`
- Modify as needed: extraction or frontend files implicated by QA

- [ ] **Step 1: Start a local server on an available non-8765 port**

Check ports:

```powershell
Get-NetTCPConnection -State Listen |
  Select-Object -ExpandProperty LocalPort |
  Sort-Object -Unique
```

Start the server on the first free preferred port among `5178`, `5179`, `5180`:

```powershell
Start-Process python `
  -ArgumentList "-m","http.server","5178","--bind","127.0.0.1" `
  -WorkingDirectory "C:\Users\saifn\economics-finals-practice" `
  -WindowStyle Hidden
```

Expected: `Invoke-WebRequest http://127.0.0.1:5178/` returns status 200.

- [ ] **Step 2: Verify the complete browser workflow**

Using the in-app Browser:

1. Open the local URL.
2. Confirm available count equals `questions.json` length.
3. Confirm exactly one `.question-card` exists.
4. Confirm the question image has non-zero natural width.
5. Toggle source material and verify context appears only then.
6. Toggle markscheme and verify matching text appears.
7. Enter an answer, navigate Next then Previous, and verify persistence.
8. Filter each teacher-focus category and verify non-random coherent results.
9. Filter Paper 2, Paper 3, HL and SL.
10. Trigger answer download and confirm a file is produced.

- [ ] **Step 3: Visually inspect representative extraction eras**

Select and inspect at least:

- Three items from 2010-2013
- Three items from 2014-2021
- Three items from 2022-2025
- One item for every teacher-focus label
- One multi-page context item
- One nested label such as `(b)(ii)`

For each item verify:

- One answerable sub-question only
- No next-part sliver
- No clipped command term, diagram, table or marks
- Correct context association
- Correct markscheme label

- [ ] **Step 4: Run desktop and mobile viewport checks**

Check at:

- Desktop: 1440 x 900
- Tablet: 820 x 1180
- Mobile: 390 x 844

Verify:

- No horizontal overflow
- No overlapping filter controls, images or action buttons
- Question text remains readable
- Answer box remains accessible while viewing the question
- Navigation dimensions do not shift

- [ ] **Step 5: Fix defects at their source**

For extraction defects:

- Change `boundaries.py`, `taxonomy.py`, `markschemes.py` or `renderer.py`.
- Regenerate the entire dataset.
- Do not manually edit individual generated JSON records.

For UI defects:

- Add a focused frontend test where behavior is testable.
- Modify the responsible source module or CSS.

- [ ] **Step 6: Run the complete verification suite**

Run:

```powershell
python -m unittest discover -s tests -v
node --test tests/frontend.test.mjs
node --check app.js
```

Expected: all tests PASS.

- [ ] **Step 7: Write the QA report**

Create `docs\qa-report.md` containing:

- Total included questions
- Counts by Paper 2/3, HL/SL and topic
- Counts for all five teacher-focus labels
- Number excluded as out-of-scope
- Number excluded for low confidence
- Number missing markschemes
- Representative source files inspected
- Browser viewport checks
- Remaining known limitations, if any
- Final local URL

- [ ] **Step 8: Commit the verified build**

```powershell
git add .
git commit -m "test: verify economics practice workflow end to end"
```

- [ ] **Step 9: Deliver**

Provide:

- Clickable local project path
- Running local URL
- Total question count
- Teacher-focus counts
- Test results
- Any honest markscheme or extraction limitations

