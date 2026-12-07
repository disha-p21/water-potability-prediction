"""Shared constants for the water potability project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "water_potability.csv"
MODEL_DIR = ROOT / "models"
FIG_DIR = ROOT / "reports" / "figures"

TARGET = "Potability"
FEATURES = [
    "ph", "Hardness", "Solids", "Chloramines", "Sulfate",
    "Conductivity", "Organic_carbon", "Trihalomethanes", "Turbidity",
]
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Plausible physical ranges used to validate user input (not safety limits).
INPUT_RANGES = {
    "ph": (0.0, 14.0),
    "Hardness": (0.0, 1000.0),
    "Solids": (0.0, 100000.0),
    "Chloramines": (0.0, 20.0),
    "Sulfate": (0.0, 1000.0),
    "Conductivity": (0.0, 2000.0),
    "Organic_carbon": (0.0, 50.0),
    "Trihalomethanes": (0.0, 200.0),
    "Turbidity": (0.0, 20.0),
}
