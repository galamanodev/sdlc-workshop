# Spec: Percentages and a current leader

Status: Approved (2026-12-16)

Amended 2026-12-16 at the user's request, after the review: a fixed chart (criteria 13-14) that
updates with every vote (criterion 15).

## Objective

Anyone looking at the poll can see at a glance who is leading and by how much, without
working it out from the chart. Each option shows its share of the vote, and 🏆 marks the
option that is leading right now.

🏆 means "currently in the lead", not "won": polls can't be closed, so every new vote can
move it.

## Scope

In scope:
- A results list above the existing chart, one row per option: share, vote count, and 🏆 for
  the leader. Example: `🏆 Salad: 60% (3)`.
- Results ordered from most to fewest votes, in both the list and the chart.
- A fixed chart: it doesn't scroll or zoom, and its axis starts at 0.

Out of scope:
- Closing a poll or declaring a final winner.
- Automatic refresh, CSV export.
- Changes to how votes are cast or how the poll is stored (`poll.json` keeps its format).
- Any other chart change, such as its colors or type.

## Success criteria

Shares and order:

1. Given votes Pizza 1, Sushi 1, Salad 3 (created in that order), the results are Salad 60%,
   Pizza 20%, Sushi 20%, in that order, each with its vote count.
2. Given 8 options with 1 vote each, every option shows `12.5%`.
3. Given 3 options with 1 vote each, every option shows `33.3%`.
4. A share that rounds to a whole number has no decimal: `42%`, not `42.0%`.
5. An exact half rounds up: 1 vote out of 16 (6.25%) shows `6.3%`.

Leader:

6. Given Salad 3, Pizza 1, Sushi 1, only Salad is marked 🏆.
7. Given Pizza 2, Sushi 2, Salad 1, both Pizza and Sushi are marked 🏆, and Salad isn't.
8. Given every option has the same number of votes, no option is marked 🏆.
9. Given 1,000 votes against 999, both show `50%` and only the first is marked 🏆.

Empty poll:

10. Given a poll with no votes, every option shows `0%` with a count of 0, in creation order,
    with no 🏆 and no error.

View:

11. After a vote is cast, the app shows the results list above the chart with the updated
    share, count and 🏆.
12. The chart's bars are in the same order as the list. The voting choices stay in creation
    order.
13. Scrolling or dragging over the chart doesn't change its range.
14. The vote axis runs from 0 to the highest count, or from 0 to 1 when nobody has voted.
15. After any vote, the bars match the list right away, without refreshing the page, also when
    the leader and the order stay the same.

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding | One decimal at most, exact halves round up, whole numbers without a decimal | Whole numbers drift too far: 8 equal options would show 13% each, 104% in total |
| Shares that don't add up to 100% | Accepted (3 × 33.3% = 99.9%) | Equal votes must always show equal shares; forcing a 100% total would break that |
| Tie for the lead | Every leading option gets 🏆 | They are all really leading |
| All options equal | No 🏆 | If everyone has it, it says nothing |
| Zero votes | `0%` for every option, no 🏆 | Same layout before and after the first vote; no votes means no leader |
| Near tie | The leader is decided by vote count, never by the rounded share | A lead hidden by rounding is still a lead |
| Order of results | Most votes first; equal counts keep creation order | The ranking is visible at a glance, and ties don't shuffle |
| Order of voting choices | Unchanged, creation order | Choices shouldn't move while someone is picking |
| Scrolling over the chart | Nothing moves; the page scrolls as usual | A moving axis is confusing, and votes can't go below 0 |
| Very small or very large share | May show `0%` with a vote, or `100%` without all the votes | The count next to it makes it clear |
| Option names with special characters (`*`, `$`) | Shown in the results list exactly as typed | Streamlit's Markdown would otherwise change how they look |

## Constraints

From `CLAUDE.md`:

- Shares, ordering and leader logic are pure functions in `poll/core.py`, each with a test in
  `tests/test_core.py` written first. `app.py` only renders.
- `tests/test_app.py` covers wiring only.
- `uv run python -m pytest -q` and `uv run python -m ruff check .` pass before every commit.
- No new dependencies.

## Open questions

- None.

## Decisions

- No ADR: the choices above are local to this feature and easy to reverse.
