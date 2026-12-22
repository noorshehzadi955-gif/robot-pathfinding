import pandas as pd
import streamlit as st

from ui.charts import bar_chart
from ui.common import PAGES, banner
from ui.history import clear_history, load_history


def page_history():
    banner("My game history", "Every finished Challenge game is saved on this computer.")

    hist = load_history()
    if not hist:
        st.info("No games yet. Finish a level in the Challenge page and it will appear here.")
        st.page_link(PAGES["challenge"], label="Play now", icon=":material/sports_esports:")
        st.stop()

    df = pd.DataFrame(hist)
    df["efficiency"] = (df["best"] / df["moves"] * 100).round(0)
    df["when"] = pd.to_datetime(df["t"], unit="s").dt.strftime("%b %d, %H:%M")

    c = st.columns(4)
    c[0].metric("Games played", len(df))
    c[1].metric("Perfect games (3 stars)", int((df.stars == 3).sum()))
    c[2].metric("Best efficiency", f"{df.efficiency.max():.0f}%")
    c[3].metric("Total wall bumps", int(df.bumps.sum()))

    left, right = st.columns(2)
    with left:
        st.subheader("Efficiency of your last games")
        st.caption("100% means you matched A*.")
        recent = df.tail(15)["efficiency"]
        bar_chart(list(range(1, len(recent) + 1)), list(recent), "Efficiency by game")
    with right:
        st.subheader("Your best game per level")
        st.caption("The game closest to A* on each level. Every map is different.")
        best = df.loc[df.groupby("level")["efficiency"].idxmax(), ["level", "moves", "best", "efficiency", "stars"]]
        best["games"] = best["level"].map(df["level"].value_counts())
        st.dataframe(best.rename(columns={"best": "A* best"}), hide_index=True, width="stretch")

    st.subheader("Recent games")
    show = df.tail(20).iloc[::-1][["when", "level", "moves", "best", "efficiency", "stars", "bumps", "hint", "sec"]]
    show = show.rename(columns={"best": "A* best", "sec": "seconds"})
    st.dataframe(show, hide_index=True, width="stretch")
    st.download_button("Download history (CSV)", data=df.drop(columns=["t"]).to_csv(index=False), file_name="history.csv", icon=":material/download:")
    if st.button("Clear history", icon=":material/delete:"):
        clear_history()
        st.rerun()
