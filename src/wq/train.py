"""Train, tune and evaluate all models; save artefacts.

Usage:  python -m wq.train          (run from src/, or with src on PYTHONPATH)

Model selection uses cross-validated F1 on the training set only. The test set
is touched once, for the final report.
"""
import json
import warnings
from datetime import UTC, datetime

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split

from .config import DATA_PATH, FEATURES, MODEL_DIR, RANDOM_STATE, TARGET, TEST_SIZE
from .modeling import model_grid


def load_data(path=DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = set(FEATURES + [TARGET]) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = df.drop_duplicates().reset_index(drop=True)
    # pH outside 0-14 is physically impossible; treat as missing, never drop the row.
    df.loc[(df["ph"] < 0) | (df["ph"] > 14), "ph"] = np.nan
    return df


def split(df):
    X, y = df[FEATURES], df[TARGET].astype(int)
    return train_test_split(X, y, test_size=TEST_SIZE, stratify=y,
                            random_state=RANDOM_STATE)


def scores(y_true, y_pred, y_prob=None) -> dict:
    out = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }
    if y_prob is not None:
        out["roc_auc"] = roc_auc_score(y_true, y_prob)
    return {k: round(float(v), 4) for k, v in out.items()}


def best_threshold(y_true, y_prob) -> float:
    """Threshold maximising F1 on out-of-fold training predictions."""
    p, r, t = precision_recall_curve(y_true, y_prob)
    f1 = 2 * p * r / np.clip(p + r, 1e-9, None)
    return float(t[np.nanargmax(f1[:-1])])


def safe_threshold(y_true, y_prob, min_precision=0.70) -> float:
    """Lowest threshold whose out-of-fold precision for 'potable' reaches
    min_precision. A false 'potable' is the dangerous error, so the app uses
    this stricter cut-off. Falls back to the max-precision threshold."""
    p, r, t = precision_recall_curve(y_true, y_prob)
    ok = np.where((p[:-1] >= min_precision) & (r[:-1] >= 0.05))[0]
    return float(t[ok[0]]) if len(ok) else float(t[np.argmax(p[:-1])])


def _curves(fitted: dict, X_te, y_te, best_name: str, max_points: int = 80) -> dict:
    """Compact held-out data for the app's charts: ROC points per model (downsampled) and
    probabilities for the selected model only (drives the threshold explorer)."""
    from sklearn.metrics import roc_curve
    out = {"generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
           "test": {"y": [int(v) for v in y_te], "models": {}}}
    for name, est in fitted.items():
        if name.startswith("Baseline"):
            continue
        p = est.predict_proba(X_te)[:, 1]
        fpr, tpr, _ = roc_curve(y_te, p)
        idx = np.unique(np.linspace(0, len(fpr) - 1, min(max_points, len(fpr))).round().astype(int))
        entry = {"fpr": [round(float(v), 3) for v in fpr[idx]], "tpr": [round(float(v), 3) for v in tpr[idx]],
                 "auc": round(float(roc_auc_score(y_te, p)), 4)}
        if name == best_name:
            entry["prob"] = [round(float(v), 4) for v in p]
        out["test"]["models"][name] = entry
    return out


def run(save: bool = True, verbose: bool = True) -> dict:
    warnings.filterwarnings("ignore")
    df = load_data()
    X_tr, X_te, y_tr, y_te = split(df)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    results, fitted = {}, {}
    for name, (pipe, grid) in model_grid().items():
        gs = GridSearchCV(pipe, grid or {"impute__strategy": ["median"]},
                          scoring="f1", cv=cv, n_jobs=-1)
        gs.fit(X_tr, y_tr)
        est = gs.best_estimator_
        prob = est.predict_proba(X_te)[:, 1]
        pred = (prob >= 0.5).astype(int)
        results[name] = {
            "cv_f1": round(float(gs.best_score_), 4),
            "best_params": {k.replace("model__", ""): v for k, v in gs.best_params_.items()
                            if k.startswith("model__")},
            "test": scores(y_te, pred, prob),
            "confusion_matrix": confusion_matrix(y_te, pred).tolist(),
        }
        fitted[name] = est
        if verbose:
            print(f"{name:22s} cv_f1={gs.best_score_:.3f}  test={results[name]['test']}")

    # Select on CV F1 (never on test), excluding the baseline.
    best_name = max((n for n in results if not n.startswith("Baseline")),
                    key=lambda n: results[n]["cv_f1"])
    best = fitted[best_name]

    oof = cross_val_predict(clone(best), X_tr, y_tr, cv=cv, method="predict_proba")[:, 1]
    thr = best_threshold(y_tr, oof)
    prob_te = best.predict_proba(X_te)[:, 1]
    tuned = scores(y_te, (prob_te >= thr).astype(int), prob_te)
    thr_safe = safe_threshold(y_tr, oof)
    safe = scores(y_te, (prob_te >= thr_safe).astype(int), prob_te)
    safe["confusion_matrix"] = confusion_matrix(y_te, (prob_te >= thr_safe).astype(int)).tolist()

    perm = permutation_importance(best, X_te, y_te, scoring="f1", n_repeats=20,
                                  random_state=RANDOM_STATE, n_jobs=-1)
    perm_imp = dict(sorted(zip(FEATURES, perm.importances_mean.round(4).tolist(), strict=True),
                           key=lambda kv: -kv[1]))
    rf = fitted["Random Forest"].named_steps["model"]
    rf_imp = dict(sorted(zip(FEATURES, rf.feature_importances_.round(4).tolist(), strict=True),
                         key=lambda kv: -kv[1]))

    report = {
        "trained_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "n_rows": int(len(df)), "n_train": int(len(X_tr)), "n_test": int(len(X_te)),
        "class_balance": {str(k): int(v) for k, v in df[TARGET].value_counts().items()},
        "models": results,
        "best_model": best_name,
        "threshold": round(thr, 4),
        "best_model_test_at_threshold": tuned,
        "safe_threshold": round(thr_safe, 4),
        "best_model_test_at_safe_threshold": safe,
        "permutation_importance_best": perm_imp,
        "rf_impurity_importance": rf_imp,
        "features": FEATURES,
        "train_medians": X_tr.median().round(4).to_dict(),
    }
    if save:
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        for name, est in fitted.items():
            if not name.startswith("Baseline"):
                joblib.dump(est, MODEL_DIR / f"{name.lower().replace(' ', '_').replace('(', '').replace(')', '')}.joblib")
        joblib.dump({"pipeline": best, "threshold": thr,
                     "safe_threshold": thr_safe, "name": best_name,
                     "features": FEATURES,
                     "train_ranges": {f: (float(X_tr[f].quantile(0.01)), float(X_tr[f].quantile(0.99)))
                                      for f in FEATURES}}, MODEL_DIR / "best_model.joblib")
        (MODEL_DIR / "metrics.json").write_text(json.dumps(report, indent=2))
        (MODEL_DIR / "curves.json").write_text(json.dumps(_curves(fitted, X_te, y_te, best_name), separators=(",", ":")))
    if verbose:
        print(f"\nBest (by CV F1): {best_name}  threshold={thr:.3f}  test@thr={tuned}")
        print(f"Safety-first threshold={thr_safe:.3f}  test={safe}")
    report["_objects"] = {"fitted": fitted, "X_te": X_te, "y_te": y_te,
                          "X_tr": X_tr, "y_tr": y_tr}
    return report


if __name__ == "__main__":
    run()
