"""Streamlit dashboard. Run: streamlit run dashboard/app.py"""
import sqlite3, pandas as pd
try:
    import streamlit as st
except ImportError:
    raise SystemExit("Install streamlit first: pip install streamlit")
st.set_page_config(page_title="Crash AI Research Lab", layout="wide")
st.title("CRASH AI RESEARCH LAB")
st.caption("Research only. No automated betting. Synthetic data is labelled.")
con=sqlite3.connect("data/crash_lab.sqlite3")
games=pd.read_sql_query("SELECT * FROM games",con)
rounds=pd.read_sql_query("""SELECT r.*,g.slug game,s.is_synthetic FROM rounds r
 JOIN games g ON g.id=r.game_id JOIN data_sources s ON s.id=r.source_id
 ORDER BY r.occurred_at_utc""",con)
c1,c2,c3=st.columns(3); c1.metric("Games",len(games)); c2.metric("Rounds",len(rounds))
c3.metric("Synthetic rounds",int(rounds["is_synthetic"].sum()) if len(rounds) else 0)
st.subheader("Rounds per game"); st.bar_chart(rounds.groupby("game").size() if len(rounds) else pd.Series(dtype=int))
game=st.selectbox("Game",games["slug"] if len(games) else ["aviator"])
sub=rounds[rounds["game"]==game]
st.subheader("Multiplier history"); st.line_chart(sub.set_index("occurred_at_cairo")["multiplier"] if len(sub) else pd.Series(dtype=float))
st.subheader("Rounds"); st.dataframe(sub.tail(200),use_container_width=True)
st.subheader("Data quality")
st.json({"missing_players":int(rounds["players_count"].isna().sum()) if len(rounds) else 0,
 "unverified":int((rounds["verification_status"]=="unverified").sum()) if len(rounds) else 0})
