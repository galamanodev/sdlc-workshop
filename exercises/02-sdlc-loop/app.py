"""Streamlit view. Keep it thin: load state, call poll.core, render."""

import altair as alt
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
# Not st.vega_lite_chart: it doesn't redraw when a vote changes a count but not the data's size.
most_votes = results[0][1]
chart = (
    alt.Chart(pd.DataFrame(results, columns=["Option", "Votes"]))
    .mark_bar()
    .encode(
        x=alt.X("Option:O", sort=None, title=""),
        y=alt.Y(
            "Votes:Q",
            title="",
            scale=alt.Scale(domain=[0, max(most_votes, 1)]),
            axis=alt.Axis(tickMinStep=1),
        ),
        tooltip=["Option:N", "Votes:Q"],
    )
)
st.altair_chart(chart)
st.caption(f"{total} votes so far")

if st.button("Reset poll"):
    store.clear()
    st.rerun()
