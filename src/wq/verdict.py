"""The single source of truth for the screening verdict.

Order of precedence (safer result always wins):
  1. any limit FAILS                                   -> NOT_POTABLE
  2. limits PASS (no caution, nothing missing) AND
     model probability >= safety threshold             -> LIKELY_POTABLE
  3. anything else (caution, missing input, low score) -> UNCERTAIN
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Verdict(StrEnum):
    NOT_POTABLE = "not_potable"
    LIKELY_POTABLE = "likely_potable"
    UNCERTAIN = "uncertain"


LABELS = {
    Verdict.NOT_POTABLE: "Not potable — exceeds a drinking-water limit",
    Verdict.LIKELY_POTABLE: "Likely potable — confirm with a certified lab test",
    Verdict.UNCERTAIN: "Uncertain — lab test required",
}


@dataclass(frozen=True)
class Decision:
    verdict: Verdict
    label: str
    reason: str


def decide(guideline_verdict: str, probability: float, safety_threshold: float) -> Decision:
    """Combine the rule screen ('pass' | 'caution' | 'fail') with the model probability."""
    if guideline_verdict not in {"pass", "caution", "fail"}:
        raise ValueError(f"unknown guideline verdict: {guideline_verdict!r}")
    if not 0.0 <= safety_threshold <= 1.0:
        raise ValueError("safety_threshold must be in [0, 1]")
    if guideline_verdict == "fail":
        v, why = Verdict.NOT_POTABLE, "At least one parameter breaks an IS 10500 / EPA limit."
    elif probability != probability:  # NaN never counts as a pass
        v, why = Verdict.UNCERTAIN, "Model probability unavailable."
    elif guideline_verdict == "pass" and probability >= safety_threshold:
        v, why = Verdict.LIKELY_POTABLE, "All limits pass and the model score clears the safety threshold."
    elif guideline_verdict == "caution":
        v, why = Verdict.UNCERTAIN, "A value is above the acceptable limit or missing."
    else:
        v, why = Verdict.UNCERTAIN, "Limits pass, but the model score is below the safety threshold."
    return Decision(v, LABELS[v], why)
