import json
import math
import py_compile
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wq import guidelines  # noqa: E402
from wq.config import FEATURES, MODEL_DIR  # noqa: E402
from wq.predict import main as predict_cli, predict, predict_batch, validate  # noqa: E402
from wq.train import load_data, split  # noqa: E402

GOOD = {
    "ph": 7.2, "Hardness": 150, "Solids": 400, "Chloramines": 2.0, "Sulfate": 150,
    "Conductivity": 350, "Organic_carbon": 2.0, "Trihalomethanes": 40, "Turbidity": 0.8,
}
DATASET_ROW = {
    "ph": 7.08, "Hardness": 196.4, "Solids": 22014.1, "Chloramines": 7.12,
    "Sulfate": 333.8, "Conductivity": 426.2, "Organic_carbon": 14.3,
    "Trihalomethanes": 66.4, "Turbidity": 3.97,
}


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


def test_compliance_summary_counts():
    checks = guidelines.check({**GOOD, "Solids": 1200, "Chloramines": 6.0})
    summary = guidelines.compliance_summary(checks)
    assert summary["regulated_total"] == 7
    assert summary["passed_count"] == 5
    assert summary["caution_features"] == ["Solids"]
    assert summary["failed_features"] == ["Chloramines"]
    assert summary["missing_features"] == []


def test_validation_rejects_bad_input():
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": 15})
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": "abc"})
    with pytest.raises(ValueError):
        validate({**GOOD, "colour": 1})
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": float("inf")})
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": float("nan")})
    with pytest.raises(ValueError):
        validate({**GOOD, "ph": True})
    assert math.isnan(validate({k: v for k, v in GOOD.items() if k != "Sulfate"})["Sulfate"])


def test_predict_contract():
    r = predict(GOOD)
    assert 0.0 <= r["probability_potable"] <= 1.0
    assert r["guideline_verdict"] == "pass"
    assert r["compliance_summary"]["passed_count"] == 7
    r2 = predict(DATASET_ROW)
    assert r2["overall"].startswith("Not potable")
    r3 = predict({k: v for k, v in GOOD.items() if k != "ph"})
    assert r3["imputed"] == ["ph"]
    assert "Solids" in r["out_of_distribution"]
    assert r2["out_of_distribution"] == []


def test_predict_batch_handles_valid_and_invalid_rows():
    df = pd.DataFrame([GOOD, DATASET_ROW, {**GOOD, "ph": 99}])
    res = predict_batch(df)
    assert len(res) == 3
    assert res.loc[0, "guideline_verdict"] == "pass"
    assert res.loc[1, "guideline_verdict"] == "fail"
    assert res.loc[2, "guideline_verdict"] == "invalid"
    assert str(res.loc[2, "overall"]).startswith("Invalid:")

    with pytest.raises(ValueError):
        predict_batch(pd.DataFrame([{"ph": 7.0}]))


def test_predict_cli_json_and_csv(tmp_path, capsys):
    rc = predict_cli([json.dumps(GOOD)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["guideline_verdict"] == "pass"

    in_csv = tmp_path / "in.csv"
    out_csv = tmp_path / "out.csv"
    pd.DataFrame([GOOD, DATASET_ROW]).to_csv(in_csv, index=False)
    rc_csv = predict_cli(["--csv", str(in_csv), "--out", str(out_csv)])
    assert rc_csv == 0
    assert out_csv.exists()
    assert len(pd.read_csv(out_csv)) == 2


def test_app_compiles_cleanly():
    py_compile.compile(str(ROOT / "app.py"), doraise=True)


def test_metrics_report_is_honest():
    m = json.loads((MODEL_DIR / "metrics.json").read_text())
    base = m["models"]["Baseline (majority)"]["test"]["accuracy"]
    best = m["models"][m["best_model"]]["test"]
    assert best["roc_auc"] > 0.55
    assert set(m["features"]) == set(FEATURES)
    assert base > 0.55
