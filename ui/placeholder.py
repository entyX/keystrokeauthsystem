"""Static stand-in data.

Everything here is hard-coded or generated from a fixed seed purely so the
layout has something to render. No model, no dataset, no scoring — those slot
in behind the same function signatures later.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# The CMU benchmark's fixed password, plus the terminating Return.
PASSWORD = ".tie5Roanl"
KEYS = [".", "t", "i", "e", "5", "R", "o", "a", "n", "l", "Return"]

SUBJECTS = [f"s{n:03d}" for n in (2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 15, 16, 17, 19, 20, 21)]

_rng = np.random.default_rng(11)


def hold_profile() -> pd.DataFrame:
    """Per-key hold (dwell) time for the enrolled template, with a +/-2sd band."""
    mean = np.array([98, 82, 71, 76, 104, 118, 79, 74, 88, 91, 126], dtype=float)
    sd = np.array([11, 8, 7, 9, 14, 17, 8, 7, 10, 11, 19], dtype=float)
    return pd.DataFrame(
        {
            "key": KEYS,
            "order": range(len(KEYS)),
            "hold": mean,
            "low": mean - 2 * sd,
            "high": mean + 2 * sd,
            "sd": sd,
        }
    )


def attempt_vs_template() -> pd.DataFrame:
    """Long-form flight times: enrolled template against the live attempt."""
    template = np.array([182, 146, 121, 168, 233, 201, 138, 129, 176, 214], dtype=float)
    attempt = template * np.array([1.42, 1.18, 1.61, 0.94, 1.73, 1.35, 1.11, 1.58, 1.29, 1.66])
    # Short form for the axis, full form for the tooltip.
    short = [f"{a}{'R' if b == 'Return' else b}" for a, b in zip(KEYS[:-1], KEYS[1:])]
    pairs = [f"{a} to {b}" for a, b in zip(KEYS[:-1], KEYS[1:])]
    return pd.DataFrame(
        {
            "digraph": short * 2,
            "pair": pairs * 2,
            "order": list(range(len(short))) * 2,
            "ms": np.concatenate([template, attempt]),
            "source": ["Enrolled template"] * len(short) + ["Current attempt"] * len(short),
        }
    )


def score_distribution() -> pd.DataFrame:
    """Genuine vs impostor distance scores, binned."""
    bins = np.round(np.linspace(0.0, 1.0, 26), 3)
    genuine = np.exp(-((bins - 0.24) ** 2) / 0.012) * 118
    impostor = np.exp(-((bins - 0.63) ** 2) / 0.030) * 96
    return pd.DataFrame(
        {
            "score": np.tile(bins, 2),
            "count": np.concatenate([genuine, impostor]).round(),
            "class": ["Genuine"] * len(bins) + ["Impostor"] * len(bins),
        }
    )


def samples_per_subject() -> pd.DataFrame:
    counts = _rng.integers(348, 401, size=len(SUBJECTS))
    return pd.DataFrame({"subject": SUBJECTS, "samples": counts})


def raw_preview(rows: int = 14) -> pd.DataFrame:
    """A slice shaped like the benchmark CSV."""
    cols = {
        "subject": np.repeat(SUBJECTS[:2], rows // 2)[:rows],
        "sessionIndex": _rng.integers(1, 9, rows),
        "rep": _rng.integers(1, 51, rows),
        "H.period": _rng.normal(0.098, 0.011, rows),
        "DD.period.t": _rng.normal(0.182, 0.024, rows),
        "UD.period.t": _rng.normal(0.084, 0.019, rows),
        "H.t": _rng.normal(0.082, 0.008, rows),
        "DD.t.i": _rng.normal(0.146, 0.021, rows),
        "UD.t.i": _rng.normal(0.064, 0.016, rows),
        "H.i": _rng.normal(0.071, 0.007, rows),
        "DD.i.e": _rng.normal(0.121, 0.018, rows),
    }
    df = pd.DataFrame(cols)
    float_cols = [c for c in df.columns if c not in ("subject", "sessionIndex", "rep")]
    df[float_cols] = df[float_cols].round(4)
    return df


def enrolment_samples(rows: int = 8) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "sample": [f"#{i:02d}" for i in range(1, rows + 1)],
            "captured": [
                "14:02:11", "14:02:19", "14:02:26", "14:02:34",
                "14:02:41", "14:02:49", "14:02:58", "14:03:06",
            ][:rows],
            "total ms": _rng.integers(1180, 1420, rows),
            "mean hold": _rng.normal(0.091, 0.006, rows).round(4),
            "mean flight": _rng.normal(0.167, 0.011, rows).round(4),
            "status": ["accepted"] * (rows - 1) + ["outlier"],
        }
    )


ATTEMPT_HOLDS = [96, 84, 118, 73, 141, 112, 81, 126, 90, 95, 168]
OUTLIER_KEYS = {"i", "5", "a", "Return"}

EVENT_LOG = [
    ("14:07:52", "DENY", "profile mismatch — subject s004, distance 0.71"),
    ("14:07:52", "SCORE", "manual override applied: dwell scale x1.45"),
    ("14:06:18", "ALLOW", "subject s004 verified, distance 0.19"),
    ("14:05:44", "WARN", "sample dropped — idle gap 4.2s mid-sequence"),
    ("14:05:03", "ALLOW", "subject s004 verified, distance 0.22"),
    ("14:04:37", "ALLOW", "subject s004 verified, distance 0.17"),
    ("14:03:06", "MODEL", "template rebuilt from 8 samples (k=5, euclidean)"),
    ("14:02:11", "ENROL", "capture session opened for s004"),
]
