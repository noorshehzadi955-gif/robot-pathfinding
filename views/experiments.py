import pandas as pd
import streamlit as st

from pathfinder.algorithms import ALGORITHMS, CORE
from pathfinder.benchmark import density_experiment, summarize
from ui.charts import box_chart, line_chart
from ui.common import banner


def page_experiments():
    banner("Density experiment", "How do obstacles change success rate, path cost and search effort?")

    c = st.columns(4)
    e_size = c[0].slider("Grid size", 20, 100, 50, key="es")
    e_trials = c[1].slider("Trials per density", 5, 100, 30)
    e_dens = c[2].multiselect("Densities", [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5],
                              default=[0.1, 0.2, 0.3, 0.4])
    e_diag = c[3].checkbox("8-directional moves", key="ed")
    e_algos = st.multiselect("Algorithms", list(ALGORITHMS), default=CORE, key="ea")
    if st.button("Run experiment", icon=":material/play_arrow:", type="primary") and e_dens and e_algos:
        bar = st.progress(0.0)
        st.session_state["df"] = density_experiment(e_size, sorted(e_dens), e_trials, e_algos,
                                                    e_diag, seed=0, progress=bar.progress)
        st.session_state["df_algos"] = e_algos
        bar.empty()
    if "df" in st.session_state:
        df, used = st.session_state["df"], st.session_state["df_algos"]
        s = summarize(df, "density")

        st.subheader("Key results")
        overall = s.groupby("algo").agg(gap=("gap_pct", "mean"), nodes=("avg_expanded", "mean"))
        lowest = s[s.density == s.density.max()].set_index("algo")["success_rate"]
        cards = st.columns(len(used))
        for col, name in zip(cards, used):
            gap = overall.loc[name, "gap"]
            gap_txt = "no data" if pd.isna(gap) else (f"+{gap:.0f}% longer" if gap > 0.05 else "always optimal")
            col.metric(name, f"{lowest[name]:.0%} success at {s.density.max():.0%}",
                       delta=gap_txt, delta_color="off")
        if "A*" in used and "BFS" in used:
            r = overall.loc["BFS", "nodes"] / overall.loc["A*", "nodes"]
            st.info(f"On average A* expanded **{r:.1f}x fewer nodes** than BFS across all densities.")

        t1, t2, t3 = st.tabs(["Line charts", "Distributions", "Table"])
        metrics = {"avg_expanded": "Nodes expanded", "avg_cost": "Path cost",
                   "avg_time_ms": "Time (ms)", "success_rate": "Success rate",
                   "gap_pct": "Optimality gap (%)", "avg_frontier": "Max frontier"}
        with t1:
            cols = st.columns(2)
            for i, (m, label) in enumerate(metrics.items()):
                with cols[i % 2]:
                    line_chart(s, m, label)
        with t2:
            st.caption("Spread across all trials (median, quartiles). Shows how unpredictable each algorithm is.")
            cols = st.columns(2)
            for i, (m, label) in enumerate([("expanded", "Nodes expanded"), ("cost", "Path cost"), ("time_ms", "Time (ms)")]):
                with cols[i % 2]:
                    box_chart(df, m, label, used)
        with t3:
            st.dataframe(s, hide_index=True, width="stretch")
        st.download_button("Download raw CSV", data=df.to_csv(index=False), file_name="density_raw.csv", icon=":material/download:")
