"""Streamlit view. Keep it thin: load state, call poll.core, render."""

import pandas as pd
import streamlit as st

from poll import store
from poll.core import create_poll, format_share, leaders, ranked_tally, total_votes, vote

st.set_page_config(page_title="Live Poll", page_icon="🗳️")
st.title("🗳️ Live Poll")

poll = store.load()

if poll is None:
    st.subheader("Create a poll")
    with st.form("create"):
        question = st.text_input("Question")
        options_text = st.text_area("Options, one per line")
        submitted = st.form_submit_button("Create poll")
    if submitted:
        try:
            store.save(create_poll(question, options_text.splitlines()))
        except ValueError as err:
            st.error(str(err))
        else:
            st.rerun()
    st.stop()

st.subheader(poll["question"])

with st.form("vote"):
    choice = st.radio("Your vote", poll["options"])
    if st.form_submit_button("Vote"):
        store.save(vote(poll, choice))
        st.rerun()

results = ranked_tally(poll)
total = total_votes(poll)
leading = leaders(poll)
for option, votes in results:
    trophy = "🏆 " if option in leading else ""
    st.text(f"{trophy}{option}: {format_share(votes, total)} ({votes})")
# Not st.bar_chart: its charts always scroll and zoom, which can show votes below zero.
most_votes = results[0][1]
st.vega_lite_chart(
    pd.DataFrame(results, columns=["Option", "Votes"]),
    {
        "mark": "bar",
        "encoding": {
            "x": {"field": "Option", "type": "ordinal", "sort": None, "title": ""},
            "y": {
                "field": "Votes",
                "type": "quantitative",
                "title": "",
                "scale": {"domain": [0, max(most_votes, 1)]},
                "axis": {"tickMinStep": 1},
            },
            "tooltip": [
                {"field": "Option", "type": "nominal"},
                {"field": "Votes", "type": "quantitative"},
            ],
        },
    },
)
st.caption(f"{total} votes so far")

if st.button("Reset poll"):
    store.clear()
    st.rerun()
