"""Chart builders. They take a frame and return an Altair chart — nothing else.

Conventions held across every chart here: 2px lines, >=8px markers with a 2px
surface ring, area washes at 10% opacity, hairline solid gridlines, one y-axis,
a legend whenever two series share a plot, and sparing direct labels. Colours
come from the active mode's palette, so every chart follows the theme toggle.
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd

from ui.theme import CRITICAL, active_palette

_SERIES_ORDER = ["Enrolled template", "Current attempt"]


def hold_profile(df: pd.DataFrame) -> alt.LayerChart:
    """Single series — dwell per key, with the +/-2sd acceptance band."""
    p = active_palette()
    base = alt.Chart(df).encode(
        x=alt.X("key:N", sort=alt.SortField("order"), title=None, axis=alt.Axis(labelAngle=0)),
    )
    band = base.mark_area(opacity=0.10, color=p["series_1"]).encode(
        y=alt.Y("low:Q", title="hold time (ms)", scale=alt.Scale(zero=False)),
        y2="high:Q",
    )
    line = base.mark_line(strokeWidth=2, color=p["series_1"], interpolate="monotone").encode(
        y="hold:Q"
    )
    dots = base.mark_point(
        size=64, filled=True, color=p["series_1"], stroke=p["surface"], strokeWidth=2
    ).encode(
        y="hold:Q",
        tooltip=[
            alt.Tooltip("key:N", title="key"),
            alt.Tooltip("hold:Q", title="hold (ms)", format=".0f"),
            alt.Tooltip("sd:Q", title="std dev", format=".1f"),
        ],
    )
    return (band + line + dots).properties(height=270)


def attempt_vs_template(df: pd.DataFrame) -> alt.LayerChart:
    """Two series — legend below, plus a direct label on the final point."""
    p = active_palette()
    color = alt.Color(
        "source:N",
        title=None,
        scale=alt.Scale(domain=_SERIES_ORDER, range=[p["series_1"], p["series_2"]]),
        legend=alt.Legend(orient="bottom", direction="horizontal", offset=12),
    )
    base = alt.Chart(df).encode(
        x=alt.X("digraph:N", sort=alt.SortField("order"), title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("ms:Q", title="flight time (ms)", scale=alt.Scale(zero=False)),
        color=color,
    )
    line = base.mark_line(strokeWidth=2, interpolate="monotone")
    dots = base.mark_point(size=64, filled=True, stroke=p["surface"], strokeWidth=2).encode(
        tooltip=[
            alt.Tooltip("pair:N", title="digraph"),
            alt.Tooltip("source:N", title="source"),
            alt.Tooltip("ms:Q", title="flight (ms)", format=".0f"),
        ]
    )
    ends = df.sort_values("order").groupby("source", as_index=False).tail(1)
    labels = (
        alt.Chart(ends)
        .mark_text(align="right", dx=-6, dy=-12, font="ui-monospace", fontSize=10, color=p["ink_2"])
        .encode(
            x=alt.X("digraph:N", sort=alt.SortField("order")),
            y="ms:Q",
            text=alt.Text("ms:Q", format=".0f"),
        )
    )
    return (line + dots + labels).properties(height=280)


def score_distribution(df: pd.DataFrame, threshold: float) -> alt.LayerChart:
    """Two overlapping distributions with the decision threshold as a rule."""
    p = active_palette()
    color = alt.Color(
        "class:N",
        title=None,
        scale=alt.Scale(domain=["Genuine", "Impostor"], range=[p["series_1"], p["series_2"]]),
        legend=alt.Legend(orient="bottom", direction="horizontal", offset=12),
    )
    base = alt.Chart(df).encode(
        x=alt.X("score:Q", title="normalised distance", scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("count:Q", title="attempts"),
        color=color,
    )
    area = base.mark_area(opacity=0.10, interpolate="monotone", line=False)
    line = base.mark_line(strokeWidth=2, interpolate="monotone").encode(
        tooltip=[
            alt.Tooltip("class:N", title="class"),
            alt.Tooltip("score:Q", title="distance", format=".2f"),
            alt.Tooltip("count:Q", title="attempts", format=".0f"),
        ]
    )
    rule = (
        alt.Chart(pd.DataFrame({"t": [threshold]}))
        .mark_rule(strokeWidth=1, color=p["ink_3"])
        .encode(x="t:Q")
    )
    caption = (
        alt.Chart(pd.DataFrame({"t": [threshold], "label": [f"threshold {threshold:.2f}"]}))
        .mark_text(
            align="left",
            dx=6,
            dy=-6,
            baseline="top",
            font="ui-monospace",
            fontSize=10,
            color=p["ink_3"],
        )
        .encode(x="t:Q", y=alt.value(0), text="label:N")
    )
    return (area + line + rule + caption).properties(height=300)


def samples_per_subject(df: pd.DataFrame) -> alt.Chart:
    """Magnitude across one dimension — one hue, capped bar thickness."""
    p = active_palette()
    return (
        alt.Chart(df)
        .mark_bar(size=14, cornerRadiusEnd=4, color=p["series_1"])
        .encode(
            x=alt.X("subject:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("samples:Q", title="repetitions"),
            tooltip=[
                alt.Tooltip("subject:N", title="subject"),
                alt.Tooltip("samples:Q", title="repetitions"),
            ],
        )
        .properties(height=250)
    )


def threshold_sweep(threshold: float) -> alt.LayerChart:
    """FAR / FRR trade-off as the threshold moves. Two series, legend below."""
    p = active_palette()
    t = np.linspace(0.05, 0.95, 40)
    frame = pd.DataFrame(
        {
            "threshold": np.tile(t, 2),
            "rate": np.concatenate(
                [1 / (1 + np.exp(-(t - 0.52) * 14)), 1 / (1 + np.exp((t - 0.38) * 16))]
            ),
            "metric": ["False accept"] * len(t) + ["False reject"] * len(t),
        }
    )
    base = alt.Chart(frame).encode(
        x=alt.X("threshold:Q", title="decision threshold", scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("rate:Q", title="rate", axis=alt.Axis(format="%")),
        color=alt.Color(
            "metric:N",
            title=None,
            scale=alt.Scale(
                domain=["False accept", "False reject"], range=[p["series_2"], p["series_1"]]
            ),
            legend=alt.Legend(orient="bottom", direction="horizontal", offset=12),
        ),
    )
    line = base.mark_line(strokeWidth=2).encode(
        tooltip=[
            alt.Tooltip("metric:N", title="metric"),
            alt.Tooltip("threshold:Q", title="threshold", format=".2f"),
            alt.Tooltip("rate:Q", title="rate", format=".1%"),
        ]
    )
    marker = (
        alt.Chart(pd.DataFrame({"t": [threshold]}))
        .mark_rule(strokeWidth=1, color=CRITICAL)
        .encode(x="t:Q")
    )
    return (line + marker).properties(height=230)
