"""Water potability screening package (leak-free ML + BIS IS 10500 / US EPA checks)."""

from .config import FEATURES, INPUT_RANGES, MODEL_DIR, TARGET
from .guidelines import LIMITS, check, compliance_summary, verdict
from .predict import load_bundle, predict, predict_batch, validate

__version__ = "1.0.0"

__all__ = [
    "FEATURES",
    "INPUT_RANGES",
    "LIMITS",
    "MODEL_DIR",
    "TARGET",
    "__version__",
    "check",
    "compliance_summary",
    "load_bundle",
    "predict",
    "predict_batch",
    "validate",
    "verdict",
]
