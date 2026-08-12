"""Dataset — source, cleaning rules, and a look at the raw timing columns."""

from __future__ import annotations

import streamlit as st

from ui import charts, components as c, placeholder as ph


def render(subject: str) -> None:
    c.page_header(
        "Module 04 — Data",
        "Keystroke benchmark",
        "The CMU keystroke dynamics dataset: 51 subjects typing one fixed "
        "passphrase across eight sessions, timed to the millisecond.",
    )

    src, stats = st.columns([1, 1.6], gap="medium")

    with src:
        with st.container(border=True):
            c.section("Source")
            st.selectbox("Dataset", ["CMU keystroke dynamics (DSL-StrongPasswordData)", "Local capture", "Upload"], key="ds_source")
            st.file_uploader("CSV", type=["csv"], label_visibility="collapsed", key="ds_upload")
            st.write("")
            c.section("Cleaning")
            st.slider("Drop samples with an idle gap over (s)", 1.0, 10.0, 3.0, 0.5, key="ds_gap")
            st.slider("Outlier z-score cutoff", 1.0, 5.0, 3.0, 0.1, key="ds_z")
            st.checkbox("Standardise features (zero mean, unit variance)", value=True, key="ds_scale")
            st.checkbox("Drop the first five repetitions per session", value=False, key="ds_warmup")
            st.write("")
            st.button("Apply", type="primary", width="stretch")

    with stats:
        with st.container(border=True):
            c.section("Coverage", "repetitions retained per subject")
            st.altair_chart(
                charts.samples_per_subject(ph.samples_per_subject()), theme=None, width="stretch"
            )
        st.write("")
        c.stat_row(
            [
                {"label": "Subjects", "value": "51"},
                {"label": "Repetitions", "value": "20,400"},
                {"label": "Features per row", "value": "31"},
                {"label": "Dropped", "value": "412", "delta": "2.0% of rows", "tone": "down"},
            ]
        )

    st.write("")
    with st.container(border=True):
        c.section("Raw rows", f"filtered to {subject} and neighbours")
        f1, f2, f3 = st.columns([1.4, 1, 1])
        with f1:
            st.multiselect("Subjects", ph.SUBJECTS, default=ph.SUBJECTS[:2], key="ds_subjects")
        with f2:
            st.selectbox("Session", ["All", "1", "2", "3", "4", "5", "6", "7", "8"], key="ds_session")
        with f3:
            st.selectbox("Feature group", ["All", "Hold (H)", "Down-down (DD)", "Up-down (UD)"], key="ds_group")
        c.table(ph.raw_preview(), height=330)
        c.note(
            "H = hold time · DD = key-down to next key-down · UD = key-up to next key-down. "
            "All values in seconds, as published."
        )
