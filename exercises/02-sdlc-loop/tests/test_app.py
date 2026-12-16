"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

import json
from pathlib import Path

import pyarrow as pa
import pytest
from streamlit.testing.v1 import AppTest

from poll import store
from poll.core import create_poll

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def poll_file(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DEFAULT_PATH", tmp_path / "poll.json")


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_create_a_poll_then_vote():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert app.subheader[0].value == "Lunch?"

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert store.load()["votes"] == {"Pizza": 0, "Sushi": 1}
    assert "1 votes so far" in app.caption[0].value


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None


def test_results_show_each_share_and_count_above_the_chart():
    store.save(create_poll("Lunch?", ["Pizza", "Sushi"]))
    app = run_app()
    assert [row.value for row in app.text] == ["Pizza: 0% (0)", "Sushi: 0% (0)"]

    app.radio[0].set_value("Pizza")
    app.button[0].click().run()

    assert [row.value for row in app.text] == ["🏆 Pizza: 100% (1)", "Sushi: 0% (0)"]
    kinds = [element.type for element in app.main]
    last_row = len(kinds) - 1 - kinds[::-1].index("text")
    assert last_row < kinds.index("vega_lite_chart")


def test_results_show_option_names_exactly_as_typed():
    store.save(create_poll("Lunch?", ["*A* $5", "B $6"]))

    app = run_app()

    assert app.text[0].value == "*A* $5: 0% (0)"


def test_list_and_chart_are_ranked_but_voting_choices_are_not():
    poll = create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])
    store.save({**poll, "votes": {"Pizza": 1, "Sushi": 1, "Salad": 3}})

    app = run_app()

    assert [row.value for row in app.text] == [
        "🏆 Salad: 60% (3)",
        "Pizza: 20% (1)",
        "Sushi: 20% (1)",
    ]
    chart = app.get("vega_lite_chart")[0].proto
    bars = pa.ipc.open_stream(chart.datasets[0].data.data).read_pandas()
    assert bars.iloc[:, 0].tolist() == ["Salad", "Pizza", "Sushi"]
    assert json.loads(chart.spec)["encoding"]["x"]["sort"] is None  # keep the data's order
    assert app.radio[0].options == ["Pizza", "Sushi", "Salad"]


def test_every_option_tied_for_the_lead_gets_a_trophy():
    poll = create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])
    store.save({**poll, "votes": {"Pizza": 2, "Sushi": 2, "Salad": 1}})

    app = run_app()

    assert [row.value for row in app.text] == [
        "🏆 Pizza: 40% (2)",
        "🏆 Sushi: 40% (2)",
        "Salad: 20% (1)",
    ]
