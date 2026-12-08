"""Table-driven checks of the single verdict implementation and the limit boundaries."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wq import guidelines  # noqa: E402
from wq.verdict import Verdict, decide  # noqa: E402

T = 0.60
CLEAN = {"ph": 7.2, "Hardness": 150, "Solids": 400, "Chloramines": 2.0, "Sulfate": 150,
         "Conductivity": 350, "Organic_carbon": 2.0, "Trihalomethanes": 40, "Turbidity": 0.8}


@pytest.mark.parametrize("g, p, expected", [
    ("fail", 0.99, Verdict.NOT_POTABLE),       # a failed limit always wins
    ("fail", 0.00, Verdict.NOT_POTABLE),
    ("pass", T, Verdict.LIKELY_POTABLE),       # threshold is inclusive
    ("pass", T - 1e-9, Verdict.UNCERTAIN),
    ("pass", 0.99, Verdict.LIKELY_POTABLE),
    ("caution", 0.99, Verdict.UNCERTAIN),      # caution can never be "likely potable"
    ("pass", math.nan, Verdict.UNCERTAIN),     # NaN never passes
])
def test_decide_table(g, p, expected):
    assert decide(g, p, T).verdict is expected


def test_decide_rejects_bad_inputs():
    with pytest.raises(ValueError):
        decide("maybe", 0.5, T)
    with pytest.raises(ValueError):
        decide("pass", 0.5, 1.5)


@pytest.mark.parametrize("feature, value, status", [
    ("Solids", 500, "ok"), ("Solids", 500.01, "above acceptable"), ("Solids", 2000, "above acceptable"),
    ("Solids", 2000.01, "fail"), ("Turbidity", 1, "ok"), ("Turbidity", 5, "above acceptable"),
    ("Turbidity", 5.01, "fail"), ("Chloramines", 4.0, "ok"), ("Chloramines", 4.01, "fail"),
    ("Trihalomethanes", 80, "ok"), ("Trihalomethanes", 80.1, "fail"),
    ("ph", 6.5, "ok"), ("ph", 8.5, "ok"), ("ph", 6.49, "fail"), ("ph", 8.51, "fail"),
    ("Conductivity", 1500, "info"), ("Sulfate", None, "missing"),
])
def test_limit_boundaries(feature, value, status):
    rows = {r["feature"]: r for r in guidelines.check({**CLEAN, feature: value})}
    assert rows[feature]["status"] == status


def test_missing_value_is_never_a_pass():
    assert guidelines.verdict(guidelines.check({**CLEAN, "Sulfate": None})) == "caution"
