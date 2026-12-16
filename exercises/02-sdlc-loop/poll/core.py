"""Poll logic as plain functions over plain data.

Nothing here touches files or Streamlit. That's what makes it easy to test: every
function takes a poll and returns a value or a new poll.
"""

from __future__ import annotations

from typing import TypedDict


class Poll(TypedDict):
    question: str
    options: list[str]
    votes: dict[str, int]


def create_poll(question: str, options: list[str]) -> Poll:
    """Return a new poll with zero votes. Surrounding whitespace and blank options are dropped."""
    question = question.strip()
    cleaned = [option.strip() for option in options if option.strip()]
    if not question:
        raise ValueError("A poll needs a question.")
    if len(cleaned) < 2:
        raise ValueError("A poll needs at least two options.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Options must be unique.")
    return {"question": question, "options": cleaned, "votes": {option: 0 for option in cleaned}}


def vote(poll: Poll, option: str) -> Poll:
    """Return a copy of the poll with one more vote for `option`."""
    if option not in poll["votes"]:
        raise ValueError(f"Unknown option: {option!r}")
    votes = {**poll["votes"], option: poll["votes"][option] + 1}
    return {**poll, "votes": votes}


def tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, in the order the options were created."""
    return [(option, poll["votes"][option]) for option in poll["options"]]


def ranked_tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, most votes first. Equal counts keep creation order."""
    return sorted(tally(poll), key=lambda result: result[1], reverse=True)


def leaders(poll: Poll) -> set[str]:
    """Options with the most votes. Empty when all options are equal, as before any vote."""
    most = max(poll["votes"].values())
    if most == min(poll["votes"].values()):
        return set()
    return {option for option, votes in poll["votes"].items() if votes == most}


def total_votes(poll: Poll) -> int:
    return sum(poll["votes"].values())


def format_share(votes: int, total: int) -> str:
    """Share of the total as text: "42%", "12.5%", or "0%" when there are no votes.

    Integer arithmetic, because round() and f"{x:.1f}" don't round every half up.
    """
    if total == 0:
        return "0%"
    tenths = (2000 * votes + total) // (2 * total)
    whole, decimal = divmod(tenths, 10)
    return f"{whole}.{decimal}%" if decimal else f"{whole}%"
