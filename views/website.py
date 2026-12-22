from pathlib import Path

import streamlit as st

from ui.common import banner


def page_website():
    banner("Project website", "The animated project site, running inside the app.")
    page = Path(__file__).resolve().parents[1] / "web" / "index.html"
    if not page.exists():
        st.warning("web/index.html is missing. Copy the web folder into the project folder.")
        return
    if hasattr(st, "iframe"):
        st.iframe(page, height=950)
    else:  # older Streamlit versions
        import streamlit.components.v1 as components
        components.html(page.read_text(encoding="utf-8"), height=950, scrolling=True)
