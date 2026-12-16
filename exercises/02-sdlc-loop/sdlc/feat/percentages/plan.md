# Plan: Percentages and a current leader

Spec: [spec.md](spec.md)

## Approach

Three small pure functions in `poll/core.py`, each tested first in `tests/test_core.py`:

| Function | Returns |
|---|---|
| `format_share(votes, total)` | The share as text: `"42%"`, `"12.5%"`, and `"0%"` when `total` is 0 |
| `ranked_tally(poll)` | `(option, votes)` pairs, most votes first, equal counts in creation order |
| `leaders(poll)` | The set of options in the lead; empty when all options are equal |

- **Rounding uses integer arithmetic.** Python's own `round()` and `f"{x:.1f}"` turn 6.25 into
  6.2, and the spec wants 6.3.
- **One rule covers both "no 🏆" cases.** When the highest and lowest counts are equal,
  nobody leads. That includes a poll with no votes.
- **`tally` stays as it is.** `ranked_tally` sorts its result.

`app.py` only renders: one `st.text` row per option above the chart, which shows names
exactly as typed, and a chart that keeps the order it's given. The chart is an
Altair chart in `st.altair_chart`: `st.bar_chart` always scrolls and zooms, and
`st.vega_lite_chart` doesn't redraw when a count changes but the data's size doesn't. Altair
comes with Streamlit.
`poll/store.py` doesn't change, and there are no new dependencies.

## Tasks

Each task leaves the app working and is one commit. They run in order, because each one
builds on the results list from the task before.

### Task 1: Show each option's share above the chart

- Acceptance criteria: spec #2, #3, #4, #5; the `0%` part of #10; the list's position, share
  and count in #11; names shown exactly as typed (edge cases).
- Test that proves it:
  - `test_core.py`: `format_share` for 1 of 8, 1 of 3, 42 of 100, 1 of 16, and 0 of 0.
  - `test_app.py`: after a vote, the rows show share and count and sit above the chart; an
    option named `*A* $5` appears unchanged.
- Files: `poll/core.py`, `app.py`, `tests/test_core.py`, `tests/test_app.py`

### Task 2: List the results from most to fewest votes

- Acceptance criteria: spec #1, #12; the creation-order part of #10.
- Test that proves it:
  - `test_core.py`: `ranked_tally` puts Salad 3 before Pizza 1 and Sushi 1, and keeps
    creation order for equal counts and for a poll with no votes.
  - `test_app.py`: the rows are ranked, the chart has the same order with its own sorting
    off, and the voting choices stay in creation order.
- Files: `poll/core.py`, `app.py`, `tests/test_core.py`, `tests/test_app.py`

### Task 3: Mark the current leader with 🏆

- Acceptance criteria: spec #6, #7, #8, #9; the no-🏆 part of #10; the 🏆 part of #11.
- Test that proves it:
  - `test_core.py`: `leaders` for a single leader, a tie for the lead, all options equal, no
    votes, and 1,000 against 999.
  - `test_app.py`: after a vote, only the leading row starts with 🏆; before any vote, no row
    does.
- Files: `poll/core.py`, `app.py`, `tests/test_core.py`, `tests/test_app.py`

### Follow-up after the review: a fixed chart

- Acceptance criteria: spec #13, #14, #15
- Test that proves it: `test_app.py`: the chart has no scroll or zoom, and its axis starts at
  0, with votes and without; a vote that doesn't change the leader still redraws it.
- Files: `app.py`, `tests/test_app.py`

### Checkpoint: after task 3

- Both checks pass: `uv run python -m pytest -q` and `uv run python -m ruff check .`
- Manual check in the running app: create a poll, look at it with no votes, vote, make a tie.

## Risks

- **Rounding drifts from the spec.** Someone could later swap the integer arithmetic for
  `round()`. The 1-of-16 test fails if that happens.
- **The chart re-sorts itself.** Vega-Lite sorts bars by default. The wiring test reads the
  chart's spec, which isn't a documented Streamlit test API, so a Streamlit upgrade could
  break the test without breaking the app.
- **A chart that's right in Python but stale in the browser.** `AppTest` doesn't run a browser.
  The redraw test checks that each vote changes the chart's spec, which is what makes Streamlit
  redraw it; only a vote in a real browser proves the bars moved.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16 after 5 questions, two of them revised
- [x] /sdlc:plan: 3 tasks
- [x] /sdlc:build: 3 of 3 tasks done, one commit each
- [x] /sdlc:test: 12 criteria and 10 edge cases mapped, 2 gaps closed, no bugs found
- [x] /sdlc:review: 1 finding (Suggestion), fixed
- [x] /sdlc:code-simplify: nothing to simplify

## Test evidence

- 2026-12-16 20:02 · task 1 RED · `uv run python -m pytest -q --continue-on-collection-errors` → 2 failed, 6 passed, 1 error (expected: no `format_share`, no result rows)
- 2026-12-16 20:02 · task 1 GREEN · `uv run python -m pytest -q` → 24 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:03 · task 1 manual · running app, 3 options: `0%` each before voting, `33.3% (1)` each after one vote apiece
- 2026-12-16 20:06 · task 2 RED · `uv run python -m pytest -q --continue-on-collection-errors` → 1 failed, 8 passed, 1 error (expected: no `ranked_tally`, rows in creation order)
- 2026-12-16 20:06 · task 2 GREEN · `uv run python -m pytest -q` → 28 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:07 · task 2 manual · running app, votes 1/1/3: Salad moved to the top of the list and the chart, voting choices didn't move
- 2026-12-16 20:09 · task 3 RED · `uv run python -m pytest -q --continue-on-collection-errors` → 2 failed, 7 passed, 1 error (expected: no `leaders`, no 🏆 in the rows)
- 2026-12-16 20:09 · task 3 GREEN · `uv run python -m pytest -q` → 33 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:10 · task 3 manual · running app: 1/1/3 → 🏆 on Salad only; 3/1/3 → 🏆 on Pizza and Salad; 3/3/3 and a new poll → no 🏆
- 2026-12-16 20:14 · gap pass · `uv run python -m pytest -q` → 35 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:15 · gap pass, new tests against wrong code in a temp copy · 4 deliberate mistakes (2 in the 🏆 marking on a tie, 2 in very small and large shares) → each failed exactly the new test for it
- 2026-12-16 20:20 · review finding 1 fixed (`streamlit>=1.50`) · `uv lock --check` → ok; `uv run python -m pytest -q` → 35 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:22 · fixed chart RED · `uv run python -m pytest -q` → 2 failed, 35 passed (expected: the chart scrolls, no fixed axis)
- 2026-12-16 20:22 · fixed chart GREEN · `uv run python -m pytest -q` → 37 passed; `uv run python -m ruff check .` → clean. One existing chart test now reads the data from another field; what it checks is the same
- 2026-12-16 20:23 · fixed chart manual · separate copy of the app: scrolling and dragging left the axis at 0-3; axis 0-1 with no votes, 0-1,000 with 1,000/999/37
- 2026-12-16 20:26 · bug reproduced in a browser · 1/1/3, one vote for Pizza → list shows 2, bar stays at 1. Cause: Streamlit's front end compares the size of chart data, not its values
- 2026-12-16 20:27 · stale chart RED · `uv run python -m pytest -q` → 1 failed, 37 passed (expected: the spec doesn't change after the vote)
- 2026-12-16 20:28 · stale chart GREEN · `uv run python -m pytest -q` → 38 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:28 · stale chart manual · same vote in a browser: the bar moves to 2 right away; a vote for Sushi too; scrolling still doesn't move the axis
- 2026-12-16 20:32 · simplify pass over `app.py`, `poll/core.py` and the tests, no code changed · `uv run python -m pytest -q` → 38 passed; `uv run python -m ruff check .` → clean
- 2026-12-16 20:35 · final run before the PR · `uv run python -m pytest -q` → 38 passed; `uv run python -m ruff check .` → clean; `uv lock --check` → ok
