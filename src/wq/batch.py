"""Pure, vectorised batch screening (no Streamlit), shared by the app and the tests."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import guidelines
from .config import FEATURES, INPUT_RANGES
from .verdict import decide

MAX_ROWS = 5000


class BatchError(ValueError):
    """The upload cannot be screened at all (empty, too large, missing columns)."""


@dataclass
class Validation:
    frame: pd.DataFrame
    ignored_columns: list[str] = field(default_factory=list)
    non_numeric_cells: int = 0
    out_of_range_rows: list[int] = field(default_factory=list)


def validate_frame(df: pd.DataFrame, max_rows: int = MAX_ROWS) -> Validation:
    if df is None or df.empty:
        raise BatchError("The file has no rows.")
    df = df.rename(columns=lambda c: str(c).strip().lstrip("﻿"))
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise BatchError(f"Missing required columns: {', '.join(missing)}")
    if len(df) > max_rows:
        raise BatchError(f"{len(df):,} rows uploaded; the limit is {max_rows:,}. Split the file.")
    raw = df[FEATURES]
    numeric = raw.apply(pd.to_numeric, errors="coerce")
    non_numeric = int(sum(((numeric[c].isna()) & raw[c].notna() & (raw[c].astype(str).str.strip() != "")).sum()
                          for c in FEATURES))
    bad = np.zeros(len(numeric), dtype=bool)
    for f in FEATURES:
        lo, hi = INPUT_RANGES[f]
        col = numeric[f]
        bad |= (col.notna() & ((col < lo) | (col > hi))).to_numpy()
    return Validation(frame=numeric.reset_index(drop=True),
                      ignored_columns=[c for c in df.columns if c not in FEATURES],
                      non_numeric_cells=non_numeric,
                      out_of_range_rows=[int(i) for i in np.flatnonzero(bad)])


def screen_frame(v: Validation, bundle: dict) -> pd.DataFrame:
    """One row per input row: probability, guideline verdict, final verdict, failed parameters."""
    X = v.frame
    probs = bundle["pipeline"].predict_proba(X[FEATURES])[:, 1]
    out = []
    bad = set(v.out_of_range_rows)
    for i, (row, p) in enumerate(zip(X.to_dict("records"), probs, strict=True)):
        if i in bad:
            out.append({"probability_potable": np.nan, "guideline_verdict": "invalid",
                        "verdict": "invalid", "overall": "Invalid — a value is outside the plausible range",
                        "failed_parameters": ""})
            continue
        checks = guidelines.check(row)
        g = guidelines.verdict(checks)
        d = decide(g, float(p), bundle["safe_threshold"])
        out.append({"probability_potable": round(float(p), 4), "guideline_verdict": g,
                    "verdict": d.verdict.value, "overall": d.label,
                    "failed_parameters": ", ".join(c["feature"] for c in checks if c["status"] == "fail")})
    return pd.DataFrame(out)


def template() -> pd.DataFrame:
    """A small example upload users can download and edit."""
    return pd.DataFrame([
        {"ph": 7.2, "Hardness": 150, "Solids": 400, "Chloramines": 2.0, "Sulfate": 150,
         "Conductivity": 350, "Organic_carbon": 2.0, "Trihalomethanes": 40, "Turbidity": 0.8},
        {"ph": 7.08, "Hardness": 196.4, "Solids": 22014.1, "Chloramines": 7.12, "Sulfate": 333.8,
         "Conductivity": 426.2, "Organic_carbon": 14.3, "Trihalomethanes": 66.4, "Turbidity": 3.97},
        {"ph": 5.9, "Hardness": 120, "Solids": 600, "Chloramines": 1.5, "Sulfate": None,
         "Conductivity": 300, "Organic_carbon": 3.0, "Trihalomethanes": 30, "Turbidity": 1.5},
    ], columns=FEATURES)
