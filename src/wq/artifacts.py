"""Load every artefact the app needs through one cached, Streamlit-free API."""
from __future__ import annotations

import json
import sys
from functools import lru_cache

import pandas as pd

from .config import DATA_PATH, MODEL_DIR


class ArtifactError(RuntimeError):
    """Raised when a model artefact is missing; the message tells the user how to fix it."""


def _require(name: str):
    path = MODEL_DIR / name
    if not path.exists():
        raise ArtifactError(f"{path} not found. Run `cd src && python -m wq.train` first.")
    return path


IN_BROWSER = sys.platform == "emscripten"  # stlite / Pyodide


@lru_cache(maxsize=1)
def load_bundle() -> dict:
    if IN_BROWSER:
        return _rebuild_bundle()
    import joblib

    return joblib.load(_require("best_model.joblib"))


def _rebuild_bundle() -> dict:
    """Refit the selected pipeline with its recorded hyper-parameters (browser build).

    A joblib file written by scikit-learn 1.9 cannot be unpickled by Pyodide's older
    scikit-learn, so the static deployment refits the same pipeline on the same pinned,
    hash-checked training split; thresholds come from the server-side metrics.json.
    """
    from .modeling import model_grid
    from .train import load_data, split

    m = load_metrics()
    pipe, _ = model_grid()[m["best_model"]]
    pipe.set_params(**{f"model__{k}": v for k, v in m["models"][m["best_model"]]["best_params"].items()})
    X_tr, _, y_tr, _ = split(load_data())
    pipe.fit(X_tr, y_tr)
    return {"pipeline": pipe, "threshold": m["threshold"], "safe_threshold": m["safe_threshold"],
            "name": m["best_model"], "features": m["features"],
            "train_ranges": {f: (float(X_tr[f].quantile(0.01)), float(X_tr[f].quantile(0.99))) for f in m["features"]}}


@lru_cache(maxsize=1)
def load_metrics() -> dict:
    return json.loads(_require("metrics.json").read_text())


@lru_cache(maxsize=1)
def load_curves() -> dict:
    return json.loads(_require("curves.json").read_text())


@lru_cache(maxsize=1)
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def load_benchmark() -> pd.DataFrame | None:
    path = MODEL_DIR.parent / "reports" / "benchmarks" / "ledger.csv"
    return pd.read_csv(path) if path.exists() else None
