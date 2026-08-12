"""Login simulation — the view a demo actually gets driven from.

Layout only. The controls are wired to nothing; the verdict is chosen by the
preview switch so both outcomes can be reviewed side by side.
"""

from __future__ import annotations

import streamlit as st

from ui import charts, components as c, placeholder as ph

ALERT = "SECURITY ALERT: BEHAVIORAL PROFILE MISMATCH DETECTED."

_STATES = {
    "Idle": (
        "idle",
        "No attempt scored",
        "Type the passphrase and run the check. The template for the selected "
        "subject is loaded and ready.",
    ),
    "Granted": (
        "allow",
        "Access granted",
        "Cadence falls inside the enrolled envelope — distance "
        "<code>0.19</code> against a threshold of <code>0.45</code>",
    ),
    "Denied": (
        "deny",
        ALERT,
        "Session blocked. Dwell variance exceeded the profile envelope on "
        "<code>4 of 11</code> keys — distance <code>0.71</code> against a "
        "threshold of <code>0.45</code>",
    ),
}


def render(subject: str) -> None:
    head, ctrl = st.columns([2.4, 1], vertical_alignment="bottom")
    with head:
        c.page_header(
            "Module 01 — Verification",
            "Login simulation",
            "Enter the passphrase, then bend the timing signals by hand. Anything "
            "that drifts outside the enrolled envelope is rejected before the "
            "credential is ever checked.",
        )
    with ctrl:
        state_key = st.segmented_control(
            "Preview state",
            list(_STATES),
            default="Denied",
            key="verdict_preview",
        ) or "Idle"
        st.write("")

    state, headline, body = _STATES[state_key]
    denied = state == "deny"
    c.verdict(state, headline, body)
    st.write("")

    left, right = st.columns([1.45, 1], gap="medium")

    with left:
        with st.container(border=True):
            c.section("Credential entry", f"subject {subject}")
            st.text_input(
                "Passphrase",
                value=ph.PASSWORD,
                type="password",
                key="auth_pass",
            )
            st.caption("Fixed benchmark passphrase — every subject types the same string.")

            st.write("")
            c.section("Manual timing override", "simulate a different pair of hands")
            o1, o2 = st.columns(2)
            with o1:
                st.slider("Dwell scale", 0.5, 2.0, 1.45, 0.01, key="ov_dwell")
                st.slider("Flight scale", 0.5, 2.0, 1.38, 0.01, key="ov_flight")
            with o2:
                st.slider("Jitter (ms)", 0, 120, 34, 1, key="ov_jitter")
                st.slider("Typing speed (wpm)", 20, 140, 52, 1, key="ov_wpm")

            st.write("")
            b1, b2, _ = st.columns([1.1, 1, 1.4])
            with b1:
                st.button("Run check", type="primary", width="stretch")
            with b2:
                st.button("Reset", width="stretch")

    with right:
        with st.container(border=True):
            c.section("Match score", "lower is closer")
            c.meter("scaled distance", 0.71 if denied else 0.19, 0.45, invert=True)
            st.write("")
            c.kv_list(
                [
                    ("classifier", "KNN · k=5 · euclidean"),
                    ("features", "31 (11 hold · 10 down-down · 10 up-down)"),
                    ("template samples", "8"),
                    ("keys out of envelope", "4 of 11" if denied else "0 of 11"),
                    ("decision latency", "12 ms"),
                ]
            )
            st.write("")
            c.tags(
                [
                    ("Threshold 0.45", "info"),
                    ("Override active", "warn"),
                    ("Blocked", "crit") if denied else ("Verified", "good"),
                ]
            )

        with st.container(border=True):
            c.section("Attempt")
            c.stat_row(
                [
                    {"label": "Total time", "value": "2.14", "unit": "s"},
                    {"label": "Mean dwell", "value": "112", "unit": "ms"},
                ]
            )
            st.write("")
            c.stat_row(
                [
                    {"label": "Mean flight", "value": "224", "unit": "ms"},
                    {"label": "Attempts today", "value": "6"},
                ]
            )

    st.write("")
    with st.container(border=True):
        c.section("Signal comparison", "current attempt against the enrolled template")
        t1, t2, t3 = st.tabs(["Flight times", "Hold times", "Feature deltas"])
        with t1:
            st.altair_chart(
                charts.attempt_vs_template(ph.attempt_vs_template()), theme=None, width="stretch"
            )
        with t2:
            st.write("")
            c.key_strip(
                ph.KEYS,
                ph.ATTEMPT_HOLDS,
                hot=ph.OUTLIER_KEYS if denied else (),
            )
            st.write("")
            c.note(
                "Bar height is hold time per key. Highlighted caps fall outside the "
                "template's two-sigma envelope."
            )
        with t3:
            st.altair_chart(charts.hold_profile(ph.hold_profile()), theme=None, width="stretch")

    st.write("")
    with st.container(border=True):
        c.section("Session log", "most recent first")
        c.event_log(ph.EVENT_LOG)
