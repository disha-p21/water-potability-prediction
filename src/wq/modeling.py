"""Model pipelines. Imputation and scaling live inside each pipeline so they are
fit on training folds only (no test-set leakage)."""
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from .config import RANDOM_STATE


def _pipe(model, scale: bool) -> Pipeline:
    steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        steps.append(("scale", StandardScaler()))
    steps.append(("model", model))
    return Pipeline(steps)


def model_grid():
    """Return {name: (pipeline, param_grid)}. Grids are small on purpose: the
    dataset has ~2.6k training rows and weak signal, so wide searches overfit CV."""
    rs = RANDOM_STATE
    return {
        "Baseline (majority)": (_pipe(DummyClassifier(strategy="most_frequent"), False), {}),
        "Logistic Regression": (
            _pipe(LogisticRegression(class_weight="balanced", max_iter=2000), True),
            {"model__C": [0.01, 0.1, 1.0, 10.0]},
        ),
        "Decision Tree": (
            _pipe(DecisionTreeClassifier(class_weight="balanced", random_state=rs), False),
            {"model__max_depth": [4, 6, 8, 12], "model__min_samples_leaf": [5, 20, 50]},
        ),
        "Random Forest": (
            _pipe(RandomForestClassifier(n_estimators=400, class_weight="balanced",
                                         n_jobs=-1, random_state=rs), False),
            {"model__max_depth": [8, 14, None], "model__min_samples_leaf": [1, 3, 8]},
        ),
        "SVM (RBF)": (
            _pipe(SVC(kernel="rbf", class_weight="balanced", probability=True,
                      random_state=rs), True),
            # Promoted by the benchmark loop (reports/benchmarks/ledger.csv, variant V4):
            # +0.0042 CV ROC-AUC (repeat: +0.0026, both > 2 SE). Pinned exactly;
            # the previous grid was C in [0.5, 1, 3], gamma in [scale, 0.05].
            {"model__C": [3.2129], "model__gamma": [0.08737]},
        ),
        "Gradient Boosting": (
            _pipe(HistGradientBoostingClassifier(class_weight="balanced",
                                                 random_state=rs), False),
            {"model__learning_rate": [0.03, 0.1], "model__max_depth": [3, 6],
             "model__max_iter": [200]},
        ),
    }
