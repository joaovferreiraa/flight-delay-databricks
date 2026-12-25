"""Baseline model: feature preparation, sklearn pipeline and evaluation metrics."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from flight_delay.features import CATEGORICAL_FEATURES, NUMERIC_FEATURES
from flight_delay.weather import WEATHER_COLUMNS

SIDES = ["origin", "dest"]
# WMO weather codes are categories (61 = rain, 71 = snow), not quantities
WEATHER_CODE_FEATURES = [f"{side}_weather_code" for side in SIDES]
WEATHER_NUMERIC_FEATURES = [f"{side}_{c}" for side in SIDES for c in WEATHER_COLUMNS if c != "weather_code"]

CATEGORICAL = CATEGORICAL_FEATURES + WEATHER_CODE_FEATURES
NUMERIC = NUMERIC_FEATURES + WEATHER_NUMERIC_FEATURES


def prepare_features(pdf: pd.DataFrame) -> pd.DataFrame:
    """Select model columns; categories as strings so one-hot treats 1 and '1' the same way."""
    X = pdf[CATEGORICAL + NUMERIC].copy()
    for c in WEATHER_CODE_FEATURES:
        X[c] = X[c].fillna(-1).astype(int)  # -1 = no weather match
    X[CATEGORICAL] = X[CATEGORICAL].astype(str)
    X[NUMERIC] = X[NUMERIC].astype(float)
    return X


def build_logreg_pipeline() -> Pipeline:
    preprocess = ColumnTransformer([
        # Categories never seen in training (a new route) become all zeros instead of an error
        ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("numeric", Pipeline([
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),  # logistic regression is sensitive to feature scale
        ]), NUMERIC),
    ])
    return Pipeline([("preprocess", preprocess), ("classifier", LogisticRegression(max_iter=1000))])


def evaluate(y_true, proba, threshold: float = 0.5) -> dict:
    predicted = (proba >= threshold).astype(int)
    return {
        "base_rate": float(pd.Series(y_true).mean()),
        "roc_auc": roc_auc_score(y_true, proba),
        # PR-AUC is the honest metric with imbalanced classes: a random model scores the base rate
        "pr_auc": average_precision_score(y_true, proba),
        "precision_at_0_5": precision_score(y_true, predicted, zero_division=0),
        "recall_at_0_5": recall_score(y_true, predicted, zero_division=0),
        "f1_at_0_5": f1_score(y_true, predicted, zero_division=0),
    }