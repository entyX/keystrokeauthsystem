"""Keystroke Auth System — behavioural authentication simulator.

Front end only. Every control is inert and every number on screen comes from
ui/placeholder.py; the views are laid out so the real model can be dropped in
without moving anything.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from ui import placeholder as ph
from ui.theme import MODES, inject_css, preferred_mode, register_chart_theme
from views import authenticate, dataset, enrollment, model_lab

st.set_page_config(
    page_title="Keystroke Auth System",
    page_icon="assets/favicon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = {
    "Login simulation": authenticate.render,
    "Enrolment": enrollment.render,
    "Model lab": model_lab.render,
    "Dataset": dataset.render,
}


def sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.markdown(
            '<div class="cl-brand"><div class="cl-brand-mark"></div><div>'
            '<div class="cl-brand-name">Keystroke Auth</div>'
            '<div class="cl-brand-sub">system</div>'
            "</div></div>",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="cl-navlabel">Workspace</div>', unsafe_allow_html=True)
        page = st.radio("Navigation", list(PAGES), label_visibility="collapsed", key="nav")

        st.markdown('<div class="cl-navlabel">Subject</div>', unsafe_allow_html=True)
        subject = st.selectbox(
            "Subject", ph.SUBJECTS, index=2, label_visibility="collapsed", key="subject"
        )

        st.markdown('<div class="cl-navlabel">Appearance</div>', unsafe_allow_html=True)
        st.segmented_control(
            "Appearance",
            MODES,
            default=st.session_state.get("mode") or preferred_mode(),
            label_visibility="collapsed",
            key="mode",
        )

        st.markdown(
            '<div class="cl-sidefoot">'
            "template &nbsp;<span>8 samples</span><br>"
            "detector &nbsp;<span>KNN k=5</span><br>"
            "threshold &nbsp;<span>0.45</span><br>"
            "build &nbsp;<span>0.1.0 · prototype</span>"
            "</div>",
            unsafe_allow_html=True,
        )
    return page, subject


def main() -> None:
    # The toggle lives in the sidebar but the theme has to be in place before
    # anything renders, so the mode is read from session state first.
    mode = st.session_state.get("mode") or preferred_mode()
    inject_css(mode)
    register_chart_theme(mode)

    page, subject = sidebar()
    PAGES[page](subject)


main()
