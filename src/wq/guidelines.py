"""Rule-based screening against published drinking-water limits.

Sources:
  BIS IS 10500:2012 (India) — acceptable / permissible limits
  US EPA National Primary & Secondary Drinking Water Regulations
  WHO Guidelines for Drinking-water Quality, 4th ed. (acceptability aspects)
Conductivity and organic carbon have no limit in IS 10500 or EPA primary rules;
they are reported as 'info' only.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Limit:
    feature: str
    unit: str
    low: float | None      # minimum acceptable (None = no lower bound)
    acceptable: float | None
    permissible: float | None
    source: str


LIMITS = [
    Limit("ph", "pH", 6.5, 8.5, 8.5, "IS 10500:2012 / WHO / EPA secondary: 6.5–8.5"),
    Limit("Hardness", "mg/L", None, 200, 600, "IS 10500:2012: 200 acceptable, 600 permissible"),
    Limit("Solids", "mg/L (TDS)", None, 500, 2000, "IS 10500:2012: 500 acceptable, 2000 permissible"),
    Limit("Chloramines", "mg/L", None, 4.0, 4.0, "IS 10500:2012 / EPA MRDL: 4.0"),
    Limit("Sulfate", "mg/L", None, 200, 400, "IS 10500:2012: 200 acceptable, 400 permissible"),
    Limit("Trihalomethanes", "µg/L", None, 80, 80, "US EPA MCL total THMs: 80 µg/L"),
    Limit("Turbidity", "NTU", None, 1, 5, "IS 10500:2012: 1 acceptable, 5 permissible"),
    Limit("Conductivity", "µS/cm", None, None, None, "No limit in IS 10500 or EPA primary rules"),
    Limit("Organic_carbon", "mg/L", None, None, None, "No limit in IS 10500 or EPA primary rules"),
]
LIMIT_BY_FEATURE = {lim.feature: lim for lim in LIMITS}


def check(sample: dict) -> list[dict]:
    """Return one row per parameter with status 'ok' | 'above acceptable' |
    'fail' | 'info' | 'missing'."""
    rows = []
    for lim in LIMITS:
        v = sample.get(lim.feature)
        if v is None or v != v:  # None or NaN
            status = "missing"
        elif lim.acceptable is None:
            status = "info"
        elif lim.feature == "ph":
            status = "ok" if lim.low <= v <= lim.acceptable else "fail"
        elif v <= lim.acceptable:
            status = "ok"
        elif v <= lim.permissible:
            status = "above acceptable"
        else:
            status = "fail"
        rows.append({**asdict(lim), "value": v, "status": status})
    return rows


def verdict(rows: list[dict]) -> str:
    """Return overall guideline verdict: 'fail' | 'caution' | 'pass'."""
    st = {r["status"] for r in rows}
    if "fail" in st:
        return "fail"
    if "above acceptable" in st or "missing" in st:
        return "caution"
    return "pass"


def compliance_summary(rows: list[dict]) -> dict:
    """Summarize parameter compliance counts and flagged parameter names."""
    failed = [r["feature"] for r in rows if r["status"] == "fail"]
    caution = [r["feature"] for r in rows if r["status"] == "above acceptable"]
    missing = [r["feature"] for r in rows if r["status"] == "missing"]
    passed = [r["feature"] for r in rows if r["status"] == "ok"]
    regulated_total = sum(1 for r in rows if r["acceptable"] is not None)
    return {
        "passed_count": len(passed),
        "regulated_total": regulated_total,
        "failed_features": failed,
        "caution_features": caution,
        "missing_features": missing,
    }
