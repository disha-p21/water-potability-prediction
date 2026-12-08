import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wq import guidelines  # noqa: E402
from wq.config import FEATURES, MODEL_DIR  # noqa: E402
from wq.predict import predict, validate  # noqa: E402
from wq.train import load_data, split  # noqa: E402

GOOD = {"ph": 7.2, "Hardness": 150, "Solids": 400, "Chloramines": 2.0, "Sulfate": 150,
        "Conductivity": 350, "Organic_carbon": 2.0, "Trihalomethanes": 40, "Turbidity": 0.8}
DATASET_ROW = {"ph": 7.08, "Hardness": 196.4, "Solids": 22014.1, "Chloramines": 7.12,
               "Sulfate": 333.8, "Conductivity": 426.2, "Organic_carbon": 14.3,
               "Trihalomethanes": 66.4, "Turbidity": 3.97}


def test_data_clean_and_split_stratified():
    df = load_data()
    assert not df.duplicated().any()
    X_tr, X_te, y_tr, y_te = split(df)
    assert len(set(X_tr.index) & set(X_te.index)) == 0
    assert abs(y_tr.mean() - y_te.mean()) < 0.01


def test_imputer_fitted_on_train_only():
    df = load_data()
    X_tr, *_ = split(df)
    bundle = __import__("joblib").load(MODEL_DIR / "best_model.joblib")
    imp = bundle["pipeline"].named_steps["impute"]
    assert list(imp.statistics_) == pytest.approx(list(X_tr.median().values))


def test_guidelines():
    assert guidelines.verdict(guidelines.check(GOOD)) == "pass"
    assert guidelines.verdict(guidelines.check({**GOOD, "ph": 5.0})) == "fail"
    assert guidelines.verdict(guidelines.check({**GOOD, "Solids": 1200})) == "caution"
    assert guidelines.verdict(guidelines.check(DATASET_ROW)) == "fail"


def test_validation_rejects_bad_input():
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": 15})
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": "abc"})
    with pytest.raises(ValueError):
        validate({**GOOD, "colour": 1})
    assert math.isnan(validate({k: v for k, v in GOOD.items() if k != "Sulfate"})["Sulfate"])


def test_predict_contract():
    r = predict(GOOD)
    assert 0.0 <= r["probability_potable"] <= 1.0
    assert r["guideline_verdict"] == "pass"
    r2 = predict(DATASET_ROW)
    assert r2["overall"].startswith("Not potable")
    r3 = predict({k: v for k, v in GOOD.items() if k != "ph"})
    assert r3["imputed"] == ["ph"]
    assert "Solids" in r["out_of_distribution"]      # 400 mg/L is far below training TDS
    assert r2["out_of_distribution"] == []


def test_metrics_report_is_honest():
    m = json.loads((MODEL_DIR / "metrics.json").read_text())
    base = m["models"]["Baseline (majority)"]["test"]["accuracy"]
    best = m["models"][m["best_model"]]["test"]
    assert best["roc_auc"] > 0.55          # better than chance
    assert set(m["features"]) == set(FEATURES)
    assert base > 0.55                      # majority baseline is non-trivial
