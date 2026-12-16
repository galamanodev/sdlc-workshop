import pytest

from poll.core import create_poll, format_share, leaders, ranked_tally, tally, total_votes, vote


def make_poll():
    return create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])


def test_create_poll_starts_with_zero_votes():
    poll = make_poll()

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi", "Salad"]
    assert poll["votes"] == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_create_poll_trims_whitespace_and_drops_blank_options():
    poll = create_poll("  Lunch?  ", [" Pizza ", "", "   ", "Sushi"])

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi"]


def test_create_poll_needs_a_question():
    with pytest.raises(ValueError, match="question"):
        create_poll("   ", ["Pizza", "Sushi"])


def test_create_poll_needs_two_options():
    with pytest.raises(ValueError, match="two options"):
        create_poll("Lunch?", ["Pizza", ""])


def test_create_poll_rejects_duplicate_options():
    with pytest.raises(ValueError, match="unique"):
        create_poll("Lunch?", ["Pizza", "Pizza"])


def test_vote_adds_one_vote_to_the_option():
    poll = vote(make_poll(), "Sushi")

    assert poll["votes"]["Sushi"] == 1
    assert poll["votes"]["Pizza"] == 0


def test_vote_leaves_the_original_poll_unchanged():
    original = make_poll()

    vote(original, "Pizza")

    assert original["votes"]["Pizza"] == 0


def test_vote_for_an_unknown_option_raises():
    with pytest.raises(ValueError, match="Unknown option"):
        vote(make_poll(), "Burgers")


def test_tally_keeps_the_order_options_were_created_in():
    poll = vote(vote(make_poll(), "Salad"), "Salad")

    assert tally(poll) == [("Pizza", 0), ("Sushi", 0), ("Salad", 2)]


def test_total_votes_counts_every_vote():
    poll = vote(vote(vote(make_poll(), "Pizza"), "Sushi"), "Pizza")

    assert total_votes(poll) == 3


def test_total_votes_is_zero_for_a_new_poll():
    assert total_votes(make_poll()) == 0


def test_format_share_drops_the_decimal_from_a_whole_number():
    assert format_share(42, 100) == "42%"


def test_format_share_shows_one_decimal():
    assert format_share(1, 8) == "12.5%"


def test_format_share_rounds_to_one_decimal():
    assert format_share(1, 3) == "33.3%"


def test_format_share_rounds_an_exact_half_up():
    assert format_share(1, 16) == "6.3%"  # exactly 6.25%


def test_format_share_can_round_to_zero_or_a_hundred():
    assert format_share(1, 2001) == "0%"
    assert format_share(2000, 2001) == "100%"


def test_format_share_is_zero_when_nobody_voted():
    assert format_share(0, 0) == "0%"


def test_ranked_tally_puts_the_most_votes_first():
    poll = {**make_poll(), "votes": {"Pizza": 1, "Sushi": 2, "Salad": 3}}

    assert ranked_tally(poll) == [("Salad", 3), ("Sushi", 2), ("Pizza", 1)]


def test_ranked_tally_keeps_creation_order_for_equal_counts():
    poll = {**make_poll(), "votes": {"Pizza": 1, "Sushi": 1, "Salad": 3}}

    assert ranked_tally(poll) == [("Salad", 3), ("Pizza", 1), ("Sushi", 1)]


def test_ranked_tally_keeps_creation_order_when_nobody_voted():
    assert ranked_tally(make_poll()) == [("Pizza", 0), ("Sushi", 0), ("Salad", 0)]


def test_leaders_is_the_option_with_the_most_votes():
    poll = {**make_poll(), "votes": {"Pizza": 1, "Sushi": 1, "Salad": 3}}

    assert leaders(poll) == {"Salad"}


def test_leaders_includes_every_option_tied_for_the_lead():
    poll = {**make_poll(), "votes": {"Pizza": 2, "Sushi": 2, "Salad": 1}}

    assert leaders(poll) == {"Pizza", "Sushi"}


def test_leaders_is_empty_when_all_options_are_equal():
    poll = {**make_poll(), "votes": {"Pizza": 1, "Sushi": 1, "Salad": 1}}

    assert leaders(poll) == set()


def test_leaders_is_empty_when_nobody_voted():
    assert leaders(make_poll()) == set()


def test_leaders_goes_by_votes_when_the_shown_shares_are_equal():
    poll = {**create_poll("Lunch?", ["Pizza", "Sushi"]), "votes": {"Pizza": 1000, "Sushi": 999}}

    assert format_share(1000, 1999) == format_share(999, 1999) == "50%"
    assert leaders(poll) == {"Pizza"}
