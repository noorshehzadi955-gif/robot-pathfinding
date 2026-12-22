import pandas as pd
import streamlit as st

from pathfinder.algorithms import ALGORITHMS
from pathfinder.benchmark import scenario_experiment, summarize
from pathfinder.grid import parse_map, parse_scen
from ui.charts import bar_chart
from ui.common import banner


def page_benchmarks():
    banner("Benchmark maps", "Run the algorithms on real Moving AI game maps.")

    st.write("Upload a Moving AI `.map` and its `.scen` file "
             "(https://www.movingai.com/benchmarks/grids.html).")
    mf, sf = st.file_uploader("`.map` file"), st.file_uploader("`.scen` file")
    c = st.columns(3)
    limit = c[0].slider("Scenarios to run", 5, 200, 30)
    spread = c[1].checkbox("Spread across difficulty buckets", value=True)
    b_diag = c[2].checkbox("8-directional moves", value=True)
    b_algos = st.multiselect("Algorithms", list(ALGORITHMS), default=["BFS", "A*"], key="ba")
    if mf and sf and st.button("Run benchmark", icon=":material/play_arrow:", type="primary") and b_algos:
        st.session_state.pop("bm", None)
        try:
            g = parse_map(mf.getvalue().decode(), name=mf.name.rsplit(".", 1)[0])
            sc = parse_scen(sf.getvalue().decode())
            bar = st.progress(0.0)
            df = scenario_experiment(g, sc, limit, b_algos, b_diag, spread=spread, progress=bar.progress)
            bar.empty()
        except Exception as e:  # bad or mismatched upload
            st.error(f"Could not run these files. Check that the .map and .scen belong together. Details: {e}")
        else:
            st.session_state["bm"] = {"size": f"{g.width}x{g.height}", "density": g.density,
                                      "count": min(limit, len(sc)), "df": df, "algos": list(b_algos),
                                      "name": mf.name}

    if "bm" not in st.session_state:
        return
    saved = st.session_state["bm"]
    df, res = saved["df"], summarize(saved["df"], "map")
    st.caption(f"Last run: {saved['name']}")
    top = st.columns(3)
    top[0].metric("Map size", saved["size"])
    top[1].metric("Obstacle density", f"{saved['density']:.1%}")
    top[2].metric("Scenarios", saved["count"])
    cards = st.columns(len(saved["algos"]))
    for col, name in zip(cards, saved["algos"]):
        row = res[res.algo == name].iloc[0]
        gap = "no data" if pd.isna(row.gap_pct) else ("optimal" if row.gap_pct < 0.05 else f"+{row.gap_pct:.2f}% gap")
        col.metric(name, f"{row.success_rate:.0%} success", delta=gap, delta_color="off")
    if "avg_expanded" in res:
        bar_chart(list(res["algo"]), list(res["avg_expanded"]), "Average nodes expanded (lower is better)", unit=" nodes")
    st.dataframe(res, hide_index=True, width="stretch")
    st.download_button("Download raw CSV", data=df.to_csv(index=False), file_name="benchmark_raw.csv", icon=":material/download:")
