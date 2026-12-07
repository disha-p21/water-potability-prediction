"""Inference: ML probability + guideline screen -> one combined screening result.

CLI examples:
  python -m wq.predict '{"ph":7.1,"Hardness":180,...}'
  python -m wq.predict --file sample.json
  python -m wq.predict --csv data/samples.csv --out results.csv
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from . import guidelines
from .config import FEATURES, INPUT_RANGES, MODEL_DIR


@lru_cache(maxsize=1)
def load_bundle(path=None):
    return joblib.load(path or MODEL_DIR / "best_model.joblib")


def validate(sample: dict) -> dict:
    """Validate and coerce raw sample inputs to finite floats or NaN for missing values."""
    unknown = set(sample) - set(FEATURES)
    if unknown:
        raise ValueError(f"Unknown fields: {sorted(unknown)}")
    clean = {}
    for f in FEATURES:
        v = sample.get(f)
        if v is None or v == "":
            clean[f] = float("nan")  # imputed by the pipeline's median
            continue
        if isinstance(v, bool):
            raise ValueError(f"{f} must be numeric, got {v!r}")
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ValueError(f"{f} must be numeric, got {v!r}") from None
        if not math.isfinite(v):
            raise ValueError(f"{f} must be a finite number, got {v!r}")
        lo, hi = INPUT_RANGES[f]
        if not lo <= v <= hi:
            raise ValueError(f"{f}={v} outside plausible range [{lo}, {hi}]")
        clean[f] = v
    return clean


def predict(sample: dict, bundle=None) -> dict:
    """Screen one water sample using both ML probability and regulatory limits."""
    b = bundle or load_bundle()
    x = validate(sample)
    prob = float(b["pipeline"].predict_proba(pd.DataFrame([x], columns=FEATURES))[:, 1][0])
    rows = guidelines.check(x)
    g = guidelines.verdict(rows)
    summary = guidelines.compliance_summary(rows)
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
        "compliance_summary": summary,
        "overall": overall,
        "imputed": [f for f in FEATURES if x[f] != x[f]],
        "out_of_distribution": [
            f
            for f, (lo, hi) in b.get("train_ranges", {}).items()
            if x[f] == x[f] and not lo <= x[f] <= hi
        ],
    }


def predict_batch(df: pd.DataFrame, bundle=None, max_rows: int = 5000) -> pd.DataFrame:
    """Screen a DataFrame of water samples, recording per-row validation errors safely."""
    missing_cols = [c for c in FEATURES if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    b = bundle or load_bundle()
    subset = df.head(max_rows).reset_index(drop=True)
    outcomes = []
    for _, row in subset[FEATURES].iterrows():
        rec = {k: (None if pd.isna(v) else v) for k, v in row.items()}
        try:
            r = predict(rec, b)
            summary = r["compliance_summary"]
            outcomes.append(
                {
                    "probability_potable": r["probability_potable"],
                    "guideline_verdict": r["guideline_verdict"],
                    "overall": r["overall"],
                    "failed_limits": ", ".join(summary["failed_features"]) or "None",
                    "caution_limits": ", ".join(summary["caution_features"]) or "None",
                    "imputed_count": len(r["imputed"]),
                    "ood_count": len(r["out_of_distribution"]),
                }
            )
        except ValueError as exc:
            outcomes.append(
                {
                    "probability_potable": None,
                    "guideline_verdict": "invalid",
                    "overall": f"Invalid: {exc}",
                    "failed_limits": "",
                    "caution_limits": "",
                    "imputed_count": None,
                    "ood_count": None,
                }
            )
    return pd.concat([subset, pd.DataFrame(outcomes)], axis=1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m wq.predict",
        description="Screen water samples with leak-free ML + BIS IS 10500 / US EPA rules.",
    )
    parser.add_argument("payload", nargs="?", help="JSON object representing one water sample.")
    parser.add_argument("--file", type=Path, help="Path to a JSON file representing one sample.")
    parser.add_argument("--csv", type=Path, help="Path to a CSV file for batch screening.")
    parser.add_argument("--out", type=Path, help="Output CSV path when using --csv.")
    args = parser.parse_args(argv)

    if args.csv:
        df = pd.read_csv(args.csv)
        res = predict_batch(df)
        if args.out:
            res.to_csv(args.out, index=False)
            print(f"Screened {len(res)} rows -> {args.out}")
        else:
            print(res.to_csv(index=False))
        return 0

    if args.file:
        sample = json.loads(args.file.read_text(encoding="utf-8"))
    elif args.payload:
        sample = json.loads(args.payload)
    else:
        parser.error("Provide a JSON payload, --file, or --csv.")
        return 2

    print(json.dumps(predict(sample), indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
