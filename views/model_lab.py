"""Model lab — classifier settings, threshold, and the resulting error trade-off."""

from __future__ import annotations

import streamlit as st

from ui import charts, components as c, placeholder as ph


def render(subject: str) -> None:
    c.page_header(
        "Module 03 — Model",
        "Classifier & threshold",
        "One detector per subject: genuine repetitions on one side, injected "
        "impostor sequences on the other. The threshold decides where the line falls.",
    )

    cfg, res = st.columns([1, 1.9], gap="medium")

    with cfg:
        with st.container(border=True):
            c.section("Detector", f"subject {subject}")
            algo = st.selectbox("Algorithm", ["K-nearest neighbours", "Support vector machine", "Manhattan distance"], key="ml_algo")
            if algo == "K-nearest neighbours":
                st.slider("Neighbours (k)", 1, 15, 5, key="ml_k")
                st.selectbox("Distance metric", ["Euclidean", "Manhattan", "Mahalanobis"], key="ml_metric")
            elif algo == "Support vector machine":
                st.selectbox("Kernel", ["RBF", "Linear", "Polynomial"], key="ml_kernel")
                st.slider("nu", 0.01, 0.5, 0.1, 0.01, key="ml_nu")
            else:
                st.slider("Scaling factor", 0.5, 3.0, 1.0, 0.1, key="ml_scale")

            st.multiselect(
                "Feature groups",
                ["Hold (H)", "Down-down (DD)", "Up-down (UD)"],
                default=["Hold (H)", "Down-down (DD)", "Up-down (UD)"],
                key="ml_features",
            )
            st.slider("Decision threshold", 0.05, 0.95, 0.45, 0.01, key="ml_threshold")
            st.write("")
            st.button("Train detector", type="primary", width="stretch")

    with res:
        with st.container(border=True):
            c.section("Score separation", "genuine repetitions vs injected impostors")
            st.altair_chart(
                charts.score_distribution(ph.score_distribution(), 0.45),
                theme=None, width="stretch",
            )
        st.write("")
        c.stat_row(
            [
                {"label": "Equal error rate", "value": "6.8", "unit": "%", "delta": "-1.2 pts", "tone": "up"},
                {"label": "False accept", "value": "4.1", "unit": "%"},
                {"label": "False reject", "value": "9.5", "unit": "%", "delta": "+0.4 pts", "tone": "down"},
                {"label": "AUC", "value": "0.961"},
            ]
        )

    st.write("")
    sweep, mx = st.columns([1.6, 1], gap="medium")
    with sweep:
        with st.container(border=True):
            c.section("Threshold sweep", "where the two error rates cross")
            st.altair_chart(charts.threshold_sweep(0.45), theme=None, width="stretch")
    with mx:
        with st.container(border=True):
            c.section("Confusion matrix", "held-out split")
            c.confusion_matrix(tp=362, fn=38, fp=33, tn=767)
            st.write("")
            c.kv_list(
                [
                    ("train / test", "70 / 30"),
                    ("impostor sequences", "800 injected"),
                    ("cross-validation", "5-fold, stratified"),
                    ("last trained", "14:03:06"),
                ]
            )
