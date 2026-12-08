"""Inference: ML probability + guideline screen -> one combined screening result.

CLI:  python -m wq.predict '{"ph":7.1,"Hardness":180,...}'
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from . import guidelines
from .artifacts import load_bundle
from .config import FEATURES, INPUT_RANGES
from .verdict import decide


def validate(sample: dict) -> dict:
    unknown = set(sample) - set(FEATURES)
    if unknown:
        raise ValueError(f"Unknown fields: {sorted(unknown)}")
    clean = {}
    for f in FEATURES:
        v = sample.get(f)
        if v is None or v == "":
            clean[f] = float("nan")  # imputed by the pipeline's training median
            continue
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ValueError(f"{f} must be numeric, got {v!r}") from None
        if v != v:
            clean[f] = float("nan")
            continue
        lo, hi = INPUT_RANGES[f]
        if not lo <= v <= hi:
            raise ValueError(f"{f}={v} outside plausible range [{lo}, {hi}]")
        clean[f] = v
    return clean


def predict(sample: dict, bundle: dict | None = None) -> dict:
    b = bundle or load_bundle()
    x = validate(sample)
    prob = float(b["pipeline"].predict_proba(pd.DataFrame([x], columns=FEATURES))[:, 1][0])
    rows = guidelines.check(x)
    g = guidelines.verdict(rows)
    d = decide(g, prob, b["safe_threshold"])
    return {
        "model": b["name"],
        "probability_potable": round(prob, 4),
        "ml_label_f1_threshold": int(prob >= b["threshold"]),
        "ml_label_safety_threshold": int(prob >= b["safe_threshold"]),
        "thresholds": {"f1": round(b["threshold"], 4), "safety": round(b["safe_threshold"], 4)},
        "guideline_verdict": g,
        "guideline_checks": rows,
        "verdict": d.verdict.value,
        "overall": d.label,
        "reason": d.reason,
        "imputed": [f for f in FEATURES if x[f] != x[f]],
        "out_of_distribution": [f for f, (lo, hi) in b.get("train_ranges", {}).items()
                                if x[f] == x[f] and not lo <= x[f] <= hi],
    }


def main() -> None:
    print(json.dumps(predict(json.loads(sys.argv[1])), indent=2, default=str))


if __name__ == "__main__":
    main()
