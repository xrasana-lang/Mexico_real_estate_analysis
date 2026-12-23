"""Exploratory predictive check: property size versus location."""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "price_usd"
CATEGORICAL = ["property_type", "state"]
NUMERIC = ["area_m2", "lat", "lon"]


def _pipeline(numeric: list[str], categorical: list[str] | None = None) -> Pipeline:
    """Build a fast, regularized regression pipeline."""
    categorical = categorical or []
    transformer = ColumnTransformer(
        [
            ("numeric", StandardScaler(), numeric),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ],
        remainder="drop",
    )
    return Pipeline([("features", transformer), ("model", Ridge(alpha=1.0))])


def _metrics(
    model: Pipeline, x_test: pd.DataFrame, y_test: pd.Series
) -> dict[str, float]:
    predictions = model.predict(x_test)
    return {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
    }


def evaluate_models(
    data: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict[str, dict[str, float]]:
    """Evaluate mean, area-only, and full size-plus-location models."""
    x = data[CATEGORICAL + NUMERIC]
    y = data[TARGET]
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=test_size, random_state=random_state
    )

    baseline = DummyRegressor(strategy="mean").fit(x_train[["area_m2"]], y_train)
    baseline_predictions = baseline.predict(x_test[["area_m2"]])
    results = {
        "mean_baseline": {
            "mae": float(mean_absolute_error(y_test, baseline_predictions)),
            "rmse": float(mean_squared_error(y_test, baseline_predictions) ** 0.5),
            "r2": float(r2_score(y_test, baseline_predictions)),
        }
    }

    area_model = _pipeline(["area_m2"])
    area_model.fit(x_train, y_train)
    results["area_only"] = _metrics(area_model, x_test, y_test)

    full_model = _pipeline(NUMERIC, CATEGORICAL)
    full_model.fit(x_train, y_train)
    results["full_size_location"] = _metrics(full_model, x_test, y_test)
    return results


def main() -> None:
    """Run the check against the committed processed dataset."""
    project_root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(project_root / "data/processed/mexico-real-estate-clean.csv")
    print("Exploratory predictive check (not a valuation): size versus location")
    for name, metrics in evaluate_models(data).items():
        print(
            f"{name}: MAE=${metrics['mae']:,.0f}; "
            f"RMSE=${metrics['rmse']:,.0f}; R2={metrics['r2']:.3f}"
        )


if __name__ == "__main__":
    main()
