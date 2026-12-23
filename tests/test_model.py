import numpy as np
import pandas as pd
import pytest

from src.model import evaluate_models


@pytest.fixture
def processed_data():
    return pd.read_csv("data/processed/mexico-real-estate-clean.csv")


def test_model_evaluation_returns_all_comparisons(processed_data):
    results = evaluate_models(processed_data)
    assert set(results) == {"mean_baseline", "area_only", "full_size_location"}
    assert all(set(metrics) == {"mae", "rmse", "r2"} for metrics in results.values())


def test_model_metrics_are_finite(processed_data):
    results = evaluate_models(processed_data)
    assert all(
        np.isfinite(value) for metrics in results.values() for value in metrics.values()
    )


def test_area_only_beats_mean_baseline_on_rmse(processed_data):
    results = evaluate_models(processed_data)
    assert results["area_only"]["rmse"] < results["mean_baseline"]["rmse"]


def test_full_model_is_reproducible(processed_data):
    assert evaluate_models(processed_data) == evaluate_models(processed_data)
