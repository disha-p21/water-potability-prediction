"""Inference: ML probability + guideline screen -> one combined screening result.

CLI:  python -m wq.predict '{"ph":7.1,"Hardness":180,...}'
"""
import json
import sys
from functools import lru_cache

import joblib
import pandas as pd

from . import guidelines
from .config import FEATURES, INPUT_RANGES, MODEL_DIR


@lru_cache(maxsize=1)
def load_bundle(path=None):
    return joblib.load(path or MODEL_DIR / "best_model.joblib")


def validate(sample: dict) -> dict:
    unknown = set(sample) - set(FEATURES)
    if unknown:
        raise ValueError(f"Unknown fields: {sorted(unknown)}")
    clean = {}
    for f in FEATURES:
        v = sample.get(f)
        if v is None or v == "":
            clean[f] = float("nan")  # imputed by the pipeline's median
            continue
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ValueError(f"{f} must be numeric, got {v!r}") from None
        lo, hi = INPUT_RANGES[f]
        if not lo <= v <= hi:
            raise ValueError(f"{f}={v} outside plausible range [{lo}, {hi}]")
        clean[f] = v
    return clean


def predict(sample: dict, bundle=None) -> dict:
    b = bundle or load_bundle()
    x = validate(sample)
    prob = float(b["pipeline"].predict_proba(pd.DataFrame([x], columns=FEATURES))[:, 1][0])
    rows = guidelines.check(x)
    g = guidelines.verdict(rows)
    ml_potable = prob >= b["safe_threshold"]
    if g == "fail":
        overall = "Not potable — exceeds a drinking-water limit"
    elif ml_potable and g == "pass":
        overall = "Likely potable — confirm with a certified lab test"
    else:
        overall = "Uncertain — lab test required"
    return {
        "model": b["name"],
        "probability_potable": round(prob, 4),
        "ml_label_f1_threshold": int(prob >= b["threshold"]),
        "ml_label_safety_threshold": int(ml_potable),
        "thresholds": {"f1": round(b["threshold"], 4), "safety": round(b["safe_threshold"], 4)},
        "guideline_verdict": g,
        "guideline_checks": rows,
        "overall": overall,
        "imputed": [f for f in FEATURES if x[f] != x[f]],
        "out_of_distribution": [f for f, (lo, hi) in b.get("train_ranges", {}).items()
                                if x[f] == x[f] and not lo <= x[f] <= hi],
    }


if __name__ == "__main__":
    print(json.dumps(predict(json.loads(sys.argv[1])), indent=2, default=str))
