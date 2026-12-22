"""Robot Pathfinding Lab.
Run:  python -m streamlit run app.py
"""
import streamlit as st

from ui.common import PAGES, inject_css
from views import benchmarks, challenge, experiments, history_page, home, robot, visualizer, website

st.set_page_config(page_title="Robot Pathfinding Lab", page_icon=":material/smart_toy:", layout="wide")


# ============================================================ navigation (left sidebar)
PAGES.update({
    "home": st.Page(home.page_home, title="Home", icon=":material/home:", url_path="home", default=True),
    "challenge": st.Page(challenge.page_challenge, title="Challenge", icon=":material/sports_esports:", url_path="challenge"),
    "visualizer": st.Page(visualizer.page_visualizer, title="Visualizer", icon=":material/play_circle:", url_path="visualizer"),
    "robot": st.Page(robot.page_robot, title="Robot (sensors)", icon=":material/sensors:", url_path="robot"),
    "experiments": st.Page(experiments.page_experiments, title="Density experiment", icon=":material/monitoring:", url_path="experiments"),
    "benchmarks": st.Page(benchmarks.page_benchmarks, title="Benchmark maps", icon=":material/map:", url_path="benchmarks"),
    "history": st.Page(history_page.page_history, title="History", icon=":material/history:", url_path="history"),
    "website": st.Page(website.page_website, title="Website", icon=":material/language:", url_path="website"),
})
inject_css()
st.navigation({
    "Overview": [PAGES["home"]],
    "Play and explore": [PAGES["challenge"], PAGES["visualizer"], PAGES["robot"]],
    "Experiments": [PAGES["experiments"], PAGES["benchmarks"]],
    "My progress": [PAGES["history"]],
    "Showcase": [PAGES["website"]],
}).run()


# to run it on streamlit: 
#  python -m streamlit run app.py