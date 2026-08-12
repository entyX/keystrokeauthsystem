"""Enrolment — build a subject's typing template from repeated samples."""

from __future__ import annotations

import streamlit as st

from ui import charts, components as c, placeholder as ph


def render(subject: str) -> None:
    c.page_header(
        "Module 02 — Enrolment",
        "Typing template",
        "Collect repetitions of the passphrase until the per-key timing settles. "
        "The mean and spread of those samples become the subject's profile.",
    )

    c.stat_row(
        [
            {"label": "Samples captured", "value": "8", "delta": "target 8", "tone": "up"},
            {"label": "Accepted", "value": "7"},
            {"label": "Rejected as outliers", "value": "1", "tone": "down", "delta": "idle gap"},
            {"label": "Template stability", "value": "0.94", "delta": "+0.06 vs last build", "tone": "up"},
        ]
    )

    st.write("")
    left, right = st.columns([1, 1.5], gap="medium")

    with left:
        with st.container(border=True):
            c.section("Capture", f"subject {subject}")
            st.text_input("Passphrase", value=ph.PASSWORD, key="enrol_pass")
            st.number_input("Repetitions to collect", 3, 50, 8, key="enrol_reps")
            st.selectbox("Outlier rule", ["Idle gap > 3s", "z-score > 3", "IQR fence", "None"], key="enrol_rule")
            st.checkbox("Drop the first repetition of each session", value=True, key="enrol_warmup")
            st.write("")
            b1, b2 = st.columns(2)
            with b1:
                st.button("Start capture", type="primary", width="stretch")
            with b2:
                st.button("Rebuild", width="stretch")
            st.write("")
            c.tags([("Template current", "good"), ("8 samples", "info")])

    with right:
        with st.container(border=True):
            c.section("Hold-time profile", "mean per key, two-sigma band")
            st.altair_chart(charts.hold_profile(ph.hold_profile()), theme=None, width="stretch")

    st.write("")
    with st.container(border=True):
        c.section("Captured samples", "one row per repetition")
        c.table(ph.enrolment_samples(), height=316)
        c.note(
            "Rows marked outlier are excluded from the template — a pause mid-passphrase "
            "shifts every downstream flight time."
        )
