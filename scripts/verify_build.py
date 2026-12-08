"""Fail a build if retrained metrics drift from the committed reference.

Usage: python scripts/verify_build.py   (after `python -m wq.train`)
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ref = json.loads((ROOT / "models" / "reference_metrics.json").read_text())
m = json.loads((ROOT / "models" / "metrics.json").read_text())
data_hash = hashlib.sha256((ROOT / "data" / "water_potability.csv").read_bytes()).hexdigest()
tol = ref["tolerance"]
checks = {
    "data hash": data_hash == ref["data_sha256"],
    "best model": m["best_model"] == ref["best_model"],
    "test ROC-AUC": abs(m["models"][m["best_model"]]["test"]["roc_auc"] - ref["best_test_roc_auc"]) <= tol,
    "CV F1": abs(m["models"][m["best_model"]]["cv_f1"] - ref["best_cv_f1"]) <= tol,
    "safety threshold": abs(m["safe_threshold"] - ref["safe_threshold"]) <= 0.02,
    "safety precision": abs(m["best_model_test_at_safe_threshold"]["precision"] - ref["safe_precision"]) <= 0.03,
}
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
sys.exit(0 if all(checks.values()) else 1)
