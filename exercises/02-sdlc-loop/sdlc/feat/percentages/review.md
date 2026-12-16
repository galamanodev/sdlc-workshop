# Review: Percentages and a current leader

Reviewed 2026-12-16 by the `code-reviewer` agent in a fresh context: `d9ad614..6d63554`,
against [spec.md](spec.md) and [plan.md](plan.md).

Verdict: approve. 0 Critical, 0 Important, 1 Suggestion.

## Findings

| # | Severity | Axis | Where | Finding | Fix | Status |
|---|---|---|---|---|---|---|
| 1 | Suggestion | Architecture | `pyproject.toml:12`, `app.py:44` | `st.bar_chart(sort=False)` needs Streamlit 1.50 or later, but the project still declares `streamlit>=1.30`. With an older version that the declaration allows, the page would fail at the chart. `uv run` isn't affected: `uv.lock` pins 1.65.0. | Declare `streamlit>=1.50` and refresh `uv.lock` | fixed in `9bdfdd8` |

Finding 1 was checked against Streamlit's source: `bar_chart` has no `sort` parameter in
1.49.1 and has it in 1.50.0. An older version wasn't run.

## Checked, no findings

- **Correctness:** all 12 success criteria and 10 edge-case decisions are implemented.
  Rounding matched exact fractions for every total up to 700.
- **Readability:** names, docstrings and control flow.
- **Security:** option names are rendered as plain text; no new input, file access or
  dependencies.
- **Performance:** one sort and a few passes over the options per rerun.
- **Tests:** 11 deliberate mistakes in a temp copy, all caught by the suite.
- **Test evidence:** the red and green runs in `plan.md` were replayed and match.

## After the review

The chart moved from `st.bar_chart` to `st.altair_chart` so it can't scroll. The call that
needed Streamlit 1.50 is gone, so finding 1 no longer applies; the higher minimum stayed.
A first version with `st.vega_lite_chart` didn't redraw after some votes; that's fixed and
tested. These changes came after the reviewed commit and weren't part of the review.
