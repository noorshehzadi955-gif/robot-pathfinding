"""Saved games. Set ROBOT_LAB_SHARED=1 on an online server so each visitor gets a private history."""
import json
import os
from pathlib import Path

import streamlit as st

HIST_FILE = Path.home() / ".pathfinding_lab" / "history.json"
SHARED = os.environ.get("ROBOT_LAB_SHARED") == "1"


def load_history():
    if SHARED:
        return st.session_state.get("hist_mem", [])
    try:
        saved = json.loads(HIST_FILE.read_text())
    except (OSError, ValueError):
        saved = []
    return saved + st.session_state.get("hist_mem", [])


def save_game(rec):
    """Append one finished game. Falls back to this session if the disk is not writable."""
    if SHARED:
        st.session_state.setdefault("hist_mem", []).append(rec)
        return
    try:
        HIST_FILE.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = json.loads(HIST_FILE.read_text())
        except (OSError, ValueError):
            data = []
        HIST_FILE.write_text(json.dumps((data + [rec])[-200:]))
    except OSError:
        st.session_state.setdefault("hist_mem", []).append(rec)


def clear_history():
    st.session_state["hist_mem"] = []
    if SHARED:
        return
    try:
        HIST_FILE.unlink()
    except OSError:
        pass
