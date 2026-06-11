# Economics Finals Practice QA Report

## Dataset

- Source question-paper variants scanned: 93
- Included rendered practice cards: 502
- Paper 2 cards: 311
- Paper 3 cards: 191
- HL cards: 322
- SL cards: 142
- Combined HL/SL cards: 37
- Out-of-scope parts excluded: 1357
- Render failures: 0
- Missing extracted markschemes: 0

## Teacher Focus

- Economic growth 10-marker: 4
- Laffer curve 2-marker: 1 supplementary practice question
- Lorenz curve and calculation: 27
- Microeconomics diagram: 65
- Tax-focused: 27

The archive contains a relevant Laffer-curve question from November 2011, but it
is a 10-mark question rather than the exact predicted 2-mark format. A clearly
labelled teacher-created 2-mark supplementary question is included in the
Laffer focus collection, while the archived 10-mark question remains available
through the tax and Laffer topic/search filters.

## Automated Verification

- Python unit tests: 57 passing
- Node frontend tests: 3 passing
- JavaScript syntax checks: passing
- Generated question and context assets: all referenced files exist
- Unique manifest IDs: verified

## Browser Verification

- Exactly one question card is mounted.
- Question images load with non-zero dimensions.
- Source material is absent from the DOM until requested.
- Source material loads successfully after pressing its button.
- Markscheme is hidden by default and reveals correctly.
- Answers persist after Next/Previous navigation.
- Paper, topic and teacher-focus filters update counts.
- Answer storage starts clean under the final storage namespace.

## Visual Sampling

Verified representative crops including:

- Older 2010 essay question
- 2011 Laffer-curve question
- 2013 Lorenz/Gini diagram question
- Newer nested Paper 3 calculation question

Question regions stop at their printed mark allocation, preventing official
answer lines and subsequent source pages from appearing in the rendered card.
Shared source extracts are rendered separately and opened on demand.

## Known Limitation

Automated layout extraction depends on embedded PDF text coordinates. The
non-text donated Paper 3 scan was excluded in favor of the standard text-bearing
copy and recorded as a source collision.

## Local URL

http://127.0.0.1:5178/
