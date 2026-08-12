"""Presentation-only building blocks.

Each helper renders markup and returns nothing. No state is read or written
here, so views stay easy to wire up to real logic later.
"""

from __future__ import annotations

from html import escape
from typing import Iterable, Sequence

import pandas as pd
import streamlit as st


def _write(html: str) -> None:
    st.markdown(html, unsafe_allow_html=True)


# ---------------------------------------------------------------- headers


def page_header(eyebrow: str, title: str, lede: str = "") -> None:
    parts = [
        f'<div class="cl-eyebrow">{escape(eyebrow)}</div>',
        f'<h1 class="cl-title">{escape(title)}</h1>',
    ]
    if lede:
        parts.append(f'<p class="cl-lede">{escape(lede)}</p>')
    parts.append('<div class="cl-rule"></div>')
    _write("".join(parts))


def section(title: str, caption: str = "") -> None:
    cap = f'<div class="cl-sec-c">{escape(caption)}</div>' if caption else ""
    _write(
        f'<div class="cl-sec"><div class="cl-sec-t">{escape(title)}</div>'
        f'{cap}<div class="cl-sec-line"></div></div>'
    )


def note(text: str) -> None:
    _write(f'<div class="cl-note">{escape(text)}</div>')


def empty_state(text: str) -> None:
    _write(f'<div class="cl-empty">{escape(text)}</div>')


# ---------------------------------------------------------------- tags


def tags(items: Sequence[tuple[str, str]]) -> None:
    """items: (label, tone) where tone is good | warn | crit | info | ''."""
    chips = "".join(
        f'<span class="cl-tag {escape(tone)}"><i></i>{escape(label)}</span>'
        for label, tone in items
    )
    _write(f'<div class="cl-tagrow">{chips}</div>')


# ---------------------------------------------------------------- stats


def stat_row(items: Sequence[dict]) -> None:
    """items: {label, value, unit?, delta?, tone?} — tone is up | down | ''."""
    cells = []
    for it in items:
        unit = f"<small>{escape(it['unit'])}</small>" if it.get("unit") else ""
        delta = (
            f'<div class="cl-stat-d {escape(it.get("tone", ""))}">{escape(it["delta"])}</div>'
            if it.get("delta")
            else ""
        )
        cells.append(
            f'<div class="cl-stat"><div class="cl-stat-l">{escape(it["label"])}</div>'
            f'<div class="cl-stat-v">{escape(str(it["value"]))}{unit}</div>{delta}</div>'
        )
    cols = f"grid-template-columns: repeat({len(items)}, minmax(0, 1fr));"
    _write(f'<div class="cl-stats" style="{cols}">{"".join(cells)}</div>')


# ---------------------------------------------------------------- verdict


def verdict(state: str, headline: str, body: str) -> None:
    """state: allow | deny | idle."""
    glyph = {"allow": "&#10003;", "deny": "!", "idle": "&#183;"}.get(state, "&#183;")
    _write(
        f'<div class="cl-verdict {escape(state)}">'
        f'<div class="cl-verdict-glyph">{glyph}</div><div>'
        f'<div class="cl-verdict-h">{escape(headline)}</div>'
        f'<div class="cl-verdict-b">{body}</div></div></div>'
    )


# ---------------------------------------------------------------- meter


def meter(label: str, value: float, threshold: float, unit: str = "", invert: bool = False) -> None:
    """A single ratio against a limit. `invert` = higher is worse."""
    pct = max(0.0, min(1.0, value))
    breached = value > threshold if invert else value < threshold
    fill_class = "cl-meter-fill crit" if breached else "cl-meter-fill"
    _write(
        '<div class="cl-meter-top">'
        f'<div class="cl-meter-v">{value:.2f}<small>{escape(unit)}</small></div>'
        f'<div class="cl-meter-t">{escape(label)}</div></div>'
        '<div class="cl-meter-track">'
        f'<div class="{fill_class}" style="width: {pct * 100:.1f}%"></div>'
        f'<div class="cl-meter-mark" style="left: {threshold * 100:.1f}%"></div></div>'
        '<div class="cl-meter-foot"><span>0.00</span>'
        f'<span>threshold {threshold:.2f}</span><span>1.00</span></div>'
    )


# ---------------------------------------------------------------- key strip


def key_strip(keys: Sequence[str], holds: Sequence[float], hot: Iterable[str] = ()) -> None:
    """Key caps with a dwell-time column under each. `hot` keys render critical."""
    hot = set(hot)
    peak = max(holds) or 1
    cells = []
    for key, ms in zip(keys, holds):
        wide = " wide" if len(key) > 1 else ""
        cap = "&#9251;" if key == " " else escape(key)
        breach = key in hot
        height = max(4.0, ms / peak * 76)
        flag = " hot" if breach else ""
        # The breach marker rides the value, so the flag never depends on colour alone.
        value = f"{ms:.0f}&#8202;&#10007;" if breach else f"{ms:.0f}"
        cells.append(
            f'<div class="cl-key">'
            f'<div class="cl-key-bar"><span class="{flag.strip()}" '
            f'style="height: {height:.0f}px"></span></div>'
            f'<div class="cl-key-cap{wide}{flag}">{cap}</div>'
            f'<div class="cl-key-ms{flag}">{value}</div></div>'
        )
    _write(f'<div class="cl-keys">{"".join(cells)}</div>')


# ---------------------------------------------------------------- table


def table(df: pd.DataFrame, height: int = 320) -> None:
    """A plain HTML table.

    Deliberately not st.dataframe: that renders to a canvas themed by the
    server, so it cannot follow the in-app light/dark toggle.
    """
    numeric = {c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])}
    head = "".join(
        f'<th class="{"r" if c in numeric else ""}">{escape(str(c))}</th>' for c in df.columns
    )
    rows = []
    for _, row in df.iterrows():
        cells = "".join(
            f'<td class="{"r" if c in numeric else ""}">{escape(str(row[c]))}</td>'
            for c in df.columns
        )
        rows.append(f"<tr>{cells}</tr>")
    _write(
        f'<div class="cl-table-wrap" style="max-height: {height}px">'
        f'<table class="cl-table"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


# ---------------------------------------------------------------- kv list


def kv_list(rows: Sequence[tuple[str, str]]) -> None:
    body = "".join(
        f'<div class="cl-kv-row"><span class="cl-kv-k">{escape(k)}</span>'
        f'<span class="cl-kv-v">{escape(str(v))}</span></div>'
        for k, v in rows
    )
    _write(f'<div class="cl-kv">{body}</div>')


# ---------------------------------------------------------------- log


_LOG_TONE = {"ALLOW": "ok", "ENROL": "ok", "DENY": "no", "WARN": "wa"}


def event_log(rows: Sequence[tuple[str, str, str]]) -> None:
    body = "".join(
        f'<div class="cl-log-row"><span class="cl-log-t">{escape(t)}</span>'
        f'<span class="cl-log-k {_LOG_TONE.get(kind, "")}">{escape(kind)}</span>'
        f'<span class="cl-log-m">{escape(msg)}</span></div>'
        for t, kind, msg in rows
    )
    _write(f'<div class="cl-log">{body}</div>')


# ---------------------------------------------------------------- matrix


def confusion_matrix(tp: int, fn: int, fp: int, tn: int) -> None:
    _write(
        '<div class="cl-mx">'
        '<div class="h"></div><div class="h">pred genuine</div><div class="h">pred impostor</div>'
        f'<div class="h">act genuine</div><div class="n">{tp}</div><div class="n bad">{fn}</div>'
        f'<div class="h">act impostor</div><div class="n bad">{fp}</div><div class="n">{tn}</div>'
        "</div>"
    )
