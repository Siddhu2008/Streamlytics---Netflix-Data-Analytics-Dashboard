from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier


FEATURE_COLUMNS = ["release_year", "rating", "country"]
TARGET_COLUMN = "type"


class CountryMultiHotEncoder(BaseEstimator, TransformerMixin):
    """Encode comma-separated country names as sparse binary features."""

    def fit(self, X: Any, y: Any = None) -> "CountryMultiHotEncoder":
        values = self._values(X)
        countries = {
            country
            for value in values
            for country in self._split(value)
        }
        self.classes_ = np.asarray(sorted(countries), dtype=object)
        self._indices = {
            country: index for index, country in enumerate(self.classes_)
        }
        return self

    def transform(self, X: Any) -> sparse.csr_matrix:
        values = self._values(X)
        rows: list[int] = []
        columns: list[int] = []
        for row, value in enumerate(values):
            for country in self._split(value):
                column = self._indices.get(country)
                if column is not None:
                    rows.append(row)
                    columns.append(column)
        data = np.ones(len(rows), dtype=np.float32)
        return sparse.csr_matrix(
            (data, (rows, columns)),
            shape=(len(values), len(self.classes_)),
        )

    def get_feature_names_out(self, input_features: Any = None) -> np.ndarray:
        return np.asarray(
            [f"country_{country}" for country in self.classes_],
            dtype=object,
        )

    @staticmethod
    def _values(X: Any) -> list[Any]:
        if isinstance(X, pd.DataFrame):
            return X.iloc[:, 0].tolist()
        if isinstance(X, pd.Series):
            return X.tolist()
        return np.asarray(X, dtype=object).reshape(-1).tolist()

    @staticmethod
    def _split(value: Any) -> list[str]:
        if pd.isna(value):
            return []
        if not isinstance(value, str):
            value = str(value)
        return [
            country.strip()
            for country in value.split(",")
            if country.strip() and country.strip().lower() != "unknown"
        ]


class ToDenseTransformer(BaseEstimator, TransformerMixin):
    """Convert sparse preprocessor output for estimators requiring dense input."""

    def fit(self, X: Any, y: Any = None) -> "ToDenseTransformer":
        return self

    def transform(self, X: Any) -> np.ndarray:
        if sparse.issparse(X):
            return X.toarray()
        return np.asarray(X)


def prepare_features(data: pd.DataFrame) -> pd.DataFrame:
    """Return model inputs in the stable order used during training and inference."""
    missing_columns = set(FEATURE_COLUMNS).difference(data.columns)
    if missing_columns:
        raise ValueError(
            f"Missing required prediction features: {', '.join(sorted(missing_columns))}"
        )

    features = data.loc[:, FEATURE_COLUMNS].copy()
    features["release_year"] = pd.to_numeric(
        features["release_year"], errors="coerce"
    )
    features["rating"] = features["rating"].fillna("Unknown").astype(str)
    features["country"] = features["country"].fillna("Unknown").astype(str)
    return features


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            (
                "release_year",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                ["release_year"],
            ),
            (
                "rating",
                OneHotEncoder(handle_unknown="ignore"),
                ["rating"],
            ),
            (
                "country",
                CountryMultiHotEncoder(),
                ["country"],
            ),
        ],
        sparse_threshold=1.0,
    )


def build_classifier_pipeline(
    classifier: BaseEstimator,
    requires_dense: bool = False,
) -> Pipeline:
    steps: list[tuple[str, BaseEstimator]] = [
        ("preprocessor", build_preprocessor()),
    ]
    if requires_dense:
        steps.append(("to_dense", ToDenseTransformer()))
    steps.append(("classifier", classifier))
    return Pipeline(steps)


def candidate_classifiers(random_state: int = 42) -> dict[str, BaseEstimator]:
    """Representative supervised model families for comparison."""
    return {
        "Dummy baseline": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": LogisticRegression(
            max_iter=1500,
            class_weight="balanced",
            random_state=random_state,
        ),
        "K-nearest neighbors": KNeighborsClassifier(
            n_neighbors=15,
            weights="distance",
        ),
        "Decision tree": DecisionTreeClassifier(
            max_depth=16,
            min_samples_leaf=4,
            class_weight="balanced",
            random_state=random_state,
        ),
        "Random forest": RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=2,
            class_weight="balanced",
            n_jobs=-1,
            random_state=random_state,
        ),
        "Extra trees": ExtraTreesClassifier(
            n_estimators=200,
            min_samples_leaf=2,
            class_weight="balanced",
            n_jobs=-1,
            random_state=random_state,
        ),
        "Linear SVM": LinearSVC(
            class_weight="balanced",
            random_state=random_state,
            max_iter=5000,
        ),
        "Histogram gradient boosting": HistGradientBoostingClassifier(
            max_iter=150,
            learning_rate=0.08,
            l2_regularization=1.0,
            random_state=random_state,
        ),
    }


def prediction_frame(
    release_year: int,
    rating: str,
    country: str,
) -> pd.DataFrame:
    """Build a one-row feature frame with the training feature contract."""
    return prepare_features(
        pd.DataFrame(
            [
                {
                    "release_year": release_year,
                    "rating": rating,
                    "country": country,
                }
            ]
        )
    )
