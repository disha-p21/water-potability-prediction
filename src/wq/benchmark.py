"""Bounded benchmark loop for model variants.

Run:  python -m wq.benchmark            (from src/)

Protocol (frozen before any variant was run):
  * data: training split only (same stratified 80/20 split as train.py); the test
    split is never touched here;
  * primary metric: mean ROC-AUC over RepeatedStratifiedKFold(5 folds x 3 repeats, seed 7);
  * hard constraint (safety): precision on the "potable" class at >=20% recall
    (the app's strict operating region) must not drop more than 0.02 below baseline;
  * hard constraint: single-sample prediction latency < 50 ms;
  * secondary: Brier score (probability quality) and max-F1;
  * searched variants tune on a different CV seed (42) from the evaluation folds;
  * promotion: mean AUC gain > 2 standard errors of the paired per-fold difference.
Every run is appended to reports/benchmarks/ledger.csv.
"""
from __future__ import annotations

import csv
import json
import time
import warnings
from collections.abc import Callable
from datetime import UTC, datetime

import numpy as np
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer, SimpleImputer
from sklearn.metrics import brier_score_loss, precision_recall_curve, roc_auc_score
from sklearn.model_selection import RandomizedSearchCV, RepeatedStratifiedKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .config import ROOT
from .train import load_data, split

LEDGER = ROOT / "reports" / "benchmarks" / "ledger.csv"
EVAL_CV = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=7)
TUNE_CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
PREC_TOLERANCE = 0.02
MAX_LATENCY_MS = 50.0


def _svm(imputer) -> Pipeline:
    return Pipeline([("impute", imputer), ("scale", StandardScaler()),
                     ("model", SVC(kernel="rbf", C=1.0, gamma="scale", class_weight="balanced",
                                   probability=True, random_state=42))])


def _median() -> SimpleImputer:
    return SimpleImputer(strategy="median")


def _tuned(pipe: Pipeline, dist: dict, X, y, n_iter: int = 20) -> Pipeline:
    search = RandomizedSearchCV(pipe, dist, n_iter=n_iter, scoring="roc_auc", cv=TUNE_CV,
                                random_state=42, n_jobs=-1)
    return search.fit(X, y).best_estimator_


def variants(X, y) -> dict[str, tuple[str, Callable[[], object]]]:
    """name -> (hypothesis, factory). Each tests one idea against V0."""
    hgb_dist = {"model__learning_rate": np.logspace(-2.3, -0.7, 20),
                "model__max_leaf_nodes": [7, 15, 31, 63],
                "model__min_samples_leaf": [10, 20, 40, 80],
                "model__l2_regularization": np.logspace(-3, 1, 10),
                "model__max_iter": [150, 300, 500]}
    rf_dist = {"model__max_features": [0.3, 0.5, "sqrt", 0.7],
               "model__min_samples_leaf": [1, 2, 4, 8],
               "model__max_depth": [None, 12, 18]}
    vote = VotingClassifier([
        ("svm", SVC(C=1.0, gamma="scale", class_weight="balanced", probability=True, random_state=42)),
        ("rf", RandomForestClassifier(n_estimators=400, min_samples_leaf=3, class_weight="balanced",
                                      n_jobs=-1, random_state=42)),
        ("hgb", HistGradientBoostingClassifier(learning_rate=0.05, max_depth=6,
                                               class_weight="balanced", random_state=42)),
    ], voting="soft")
    return {
        "V0 baseline SVM": ("current production model (median impute, C=1, gamma=scale)",
                            lambda: _svm(_median())),
        "V1 SVM + KNN impute": ("neighbour-based imputation recovers signal lost to medians",
                                lambda: _svm(KNNImputer(n_neighbors=15))),
        "V2 SVM + iterative impute": ("model-based imputation recovers signal lost to medians",
                                      lambda: _svm(IterativeImputer(random_state=42, max_iter=15))),
        "V3 SVM + missing flags": ("missingness itself is informative",
                                   lambda: _svm(SimpleImputer(strategy="median", add_indicator=True))),
        "V4 SVM tuned C/gamma": ("a finer kernel search beats the coarse grid",
                                 lambda: _tuned(_svm(_median()),
                                                {"model__C": np.logspace(-1, 1.3, 30),
                                                 "model__gamma": np.logspace(-2.3, -0.3, 30)}, X, y)),
        "V5 HistGB tuned": ("regularised boosting captures interactions better than the kernel",
                            lambda: _tuned(Pipeline([("impute", _median()), ("model", HistGradientBoostingClassifier(
                                class_weight="balanced", random_state=42))]), hgb_dist, X, y)),
        "V6 RF tuned": ("more, decorrelated trees reduce variance",
                        lambda: _tuned(Pipeline([("impute", _median()), ("model", RandomForestClassifier(
                            n_estimators=600, class_weight="balanced_subsample", n_jobs=-1,
                            random_state=42))]), rf_dist, X, y, n_iter=12)),
        "V7 soft vote SVM+RF+HGB": ("averaging diverse models reduces error",
                                    lambda: Pipeline([("impute", _median()), ("scale", StandardScaler()),
                                                      ("model", vote)])),
        "V8 SVM isotonic-calibrated": ("calibration improves probability quality (Brier) at equal AUC",
                                       lambda: CalibratedClassifierCV(_svm(_median()), method="isotonic", cv=5)),
    }


def _curve_stats(y, p) -> tuple[float, float]:
    """(max F1, best precision with recall >= 0.20)."""
    pr, rc, _ = precision_recall_curve(y, p)
    f1 = float(np.nanmax(2 * pr * rc / np.clip(pr + rc, 1e-9, None)))
    ok = rc >= 0.20
    return f1, float(pr[ok].max()) if ok.any() else 0.0


def evaluate(est, X, y) -> dict:
    aucs, briers, f1s, precs = [], [], [], []
    for tr, va in EVAL_CV.split(X, y):
        model = clone(est).fit(X.iloc[tr], y.iloc[tr])
        p = model.predict_proba(X.iloc[va])[:, 1]
        aucs.append(roc_auc_score(y.iloc[va], p))
        briers.append(brier_score_loss(y.iloc[va], p))
        f1, prec = _curve_stats(y.iloc[va], p)
        f1s.append(f1)
        precs.append(prec)
    t0 = time.perf_counter()
    model = clone(est).fit(X, y)
    fit_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    for _ in range(50):
        model.predict_proba(X.iloc[[0]])
    latency_ms = (time.perf_counter() - t0) / 50 * 1000
    return {"aucs": aucs, "auc": float(np.mean(aucs)), "auc_sd": float(np.std(aucs, ddof=1)),
            "brier": float(np.mean(briers)), "max_f1": float(np.mean(f1s)),
            "prec_at_r20": float(np.mean(precs)), "fit_s": round(fit_s, 2),
            "latency_ms": round(latency_ms, 2), "fitted": model}


def _decide(name: str, r: dict, base: dict, delta: float, se: float) -> tuple[bool, str]:
    if name.startswith("V0"):
        return True, "baseline"
    constraints_ok = (r["latency_ms"] < MAX_LATENCY_MS
                      and r["prec_at_r20"] >= base["prec_at_r20"] - PREC_TOLERANCE)
    if not constraints_ok:
        return False, "reject: hard constraint (latency or potable precision)"
    if delta > 0 and delta > 2 * se:
        return True, "candidate: significant AUC gain"
    return True, "reject: within noise" if abs(delta) <= 2 * se else "reject: worse"


def run() -> list[dict]:
    warnings.filterwarnings("ignore")
    X_tr, _, y_tr, _ = split(load_data())
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    new_file = not LEDGER.exists()
    rows: list[dict] = []
    base: dict | None = None
    with LEDGER.open("a", newline="") as fh:
        writer = csv.writer(fh)
        if new_file:
            writer.writerow(["timestamp", "variant", "hypothesis", "cv", "n_train", "auc_mean", "auc_sd",
                             "delta_vs_base", "delta_se", "brier", "max_f1", "prec_at_r20", "fit_s",
                             "latency_ms", "constraints_ok", "decision"])
        for name, (hypothesis, make) in variants(X_tr, y_tr).items():
            r = evaluate(make(), X_tr, y_tr)
            base = base or r
            diff = np.array(r["aucs"]) - np.array(base["aucs"])
            se = 0.0 if name.startswith("V0") else float(diff.std(ddof=1) / np.sqrt(len(diff)))
            delta = float(diff.mean())
            ok, decision = _decide(name, r, base, delta, se)
            rows.append({"variant": name, "hypothesis": hypothesis, "auc": r["auc"], "auc_sd": r["auc_sd"],
                         "delta": delta, "se": se, "brier": r["brier"], "max_f1": r["max_f1"],
                         "prec_at_r20": r["prec_at_r20"], "fit_s": r["fit_s"],
                         "latency_ms": r["latency_ms"], "constraints_ok": ok, "decision": decision})
            writer.writerow([datetime.now(UTC).isoformat(timespec="seconds"), name, hypothesis,
                             "RSKF5x3 seed7", len(X_tr), f"{r['auc']:.4f}", f"{r['auc_sd']:.4f}",
                             f"{delta:+.4f}", f"{se:.4f}", f"{r['brier']:.4f}", f"{r['max_f1']:.4f}",
                             f"{r['prec_at_r20']:.4f}", r["fit_s"], r["latency_ms"], ok, decision])
            fh.flush()
            print(f"{name:28s} AUC {r['auc']:.4f}±{r['auc_sd']:.4f}  Δ{delta:+.4f} (2SE {2 * se:.4f})  "
                  f"Brier {r['brier']:.4f}  maxF1 {r['max_f1']:.4f}  P@R20 {r['prec_at_r20']:.3f}  "
                  f"{r['latency_ms']}ms  -> {decision}")
    (LEDGER.parent / "latest.json").write_text(json.dumps(rows, indent=2))
    return rows


if __name__ == "__main__":
    run()
