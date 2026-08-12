"""Colour tokens for both modes, CSS injection, and the Altair chart theme.

Dark is the default look. Light is a selected counterpart — its own steps from
the same ramps, validated against the light surface, not an automatic flip.
"""

from __future__ import annotations

from pathlib import Path

import altair as alt
import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"

MONO = "ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', Consolas, monospace"
SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif"

# Categorical slots 1 and 2 per mode. Both pairs validated against the mode's
# own panel surface: CVD dE 26.8 dark / 24.7 light, normal-vision 31.8 / 33.6,
# every colour >= 3:1 on its surface.
PALETTES = {
    "dark": {
        "surface": "#131316",
        "series_1": "#3987e5",
        "series_2": "#d95926",
        "ink": "#f2f2f0",
        "ink_2": "#a3a39c",
        "ink_3": "#6e6e68",
        "grid": "#212127",
        "axis": "#383840",
    },
    "light": {
        "surface": "#ffffff",
        "series_1": "#2a78d6",
        "series_2": "#eb6834",
        "ink": "#0b0b0b",
        "ink_2": "#52514e",
        "ink_3": "#898781",
        "grid": "#ebeae4",
        "axis": "#c3c2b7",
    },
}

# Status steps are fixed — never themed.
GOOD = "#0ca30c"
WARNING = "#fab219"
CRITICAL = "#d03b3b"

MODES = ("Dark", "Light")


def preferred_mode() -> str:
    """The viewer's own appearance setting, used as the toggle's default."""
    try:
        return "Light" if st.context.theme.type == "light" else "Dark"
    except Exception:
        return "Dark"


def inject_css(mode: str) -> None:
    """Base stylesheet, plus the light token overrides when light is active."""
    css = (ASSETS / "styles.css").read_text(encoding="utf-8")
    if mode == "Light":
        css += (ASSETS / "light.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def palette(mode: str) -> dict:
    return PALETTES["light" if mode == "Light" else "dark"]


def active_palette() -> dict:
    """The palette for the mode currently selected in the sidebar."""
    return palette(st.session_state.get("mode", "Dark"))


def _chart_theme(p: dict) -> dict:
    return {
        "config": {
            # Transparent so the chart sits directly on whatever panel holds it.
            "background": "transparent",
            "view": {"stroke": "transparent", "continuousHeight": 240},
            "font": SANS,
            "axis": {
                "domain": True,
                "domainColor": p["axis"],
                "domainWidth": 1,
                "grid": True,
                "gridColor": p["grid"],
                "gridWidth": 1,
                "gridDash": [],
                "tickColor": p["axis"],
                "tickSize": 4,
                "labelColor": p["ink_3"],
                "labelFont": MONO,
                "labelFontSize": 10,
                "labelPadding": 6,
                "titleColor": p["ink_3"],
                "titleFont": MONO,
                "titleFontSize": 10,
                "titleFontWeight": "normal",
                "titlePadding": 12,
            },
            # Y titles read as a unit caption above the axis, not rotated on their side.
            "axisY": {
                "titleAngle": 0,
                "titleAlign": "left",
                "titleAnchor": "start",
                "titleX": 0,
                "titleY": -12,
                "titlePadding": 0,
            },
            "legend": {
                "labelColor": p["ink_2"],
                "labelFont": SANS,
                "labelFontSize": 11,
                "titleColor": p["ink_3"],
                "titleFont": MONO,
                "titleFontSize": 9,
                "titleFontWeight": "normal",
                "symbolType": "stroke",
                "symbolStrokeWidth": 3,
                "symbolSize": 90,
                "orient": "bottom",
                "direction": "horizontal",
                "offset": 12,
                "padding": 0,
            },
            "title": {
                "color": p["ink"],
                "font": SANS,
                "fontSize": 13,
                "fontWeight": 600,
                "anchor": "start",
                "offset": 14,
                "subtitleColor": p["ink_3"],
                "subtitleFont": MONO,
                "subtitleFontSize": 10,
            },
            "text": {"font": MONO, "fontSize": 10, "color": p["ink_2"]},
            "range": {"category": [p["series_1"], p["series_2"]]},
        }
    }


def register_chart_theme(mode: str) -> None:
    """Register + enable the Altair theme (API differs across Altair 5.x/6.x)."""
    p = palette(mode)

    def theme() -> dict:
        return _chart_theme(p)

    try:  # Altair >= 5.5
        alt.theme.register("keystroke-auth", enable=True)(theme)
    except AttributeError:  # Altair 5.0 - 5.4
        alt.themes.register("keystroke-auth", theme)
        alt.themes.enable("keystroke-auth")
