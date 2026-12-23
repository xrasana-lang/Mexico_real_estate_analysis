import pandas as pd
import pytest

from src.cleaning import COLUMNS, build_dataset, clean_file1, clean_file2, clean_file3


def test_clean_file1_parses_currency_and_drops_missing_rows():
    frame = pd.DataFrame(
        {
            "property_type": ["house", "apartment"],
            "state": ["Jalisco", "Puebla"],
            "lat": [20.7, None],
            "lon": [-103.3, -98.2],
            "area_m2": [100, 80],
            "price_usd": ["$67,965.56", "$20,000.00"],
        }
    )
    result = clean_file1(frame)
    assert len(result) == 1
    assert result.loc[0, "price_usd"] == pytest.approx(67965.56)
    assert result.columns.tolist() == COLUMNS


def test_clean_file1_removes_commas_and_dollar_signs():
    frame = pd.DataFrame(
        {
            "property_type": ["house"],
            "state": ["Jalisco"],
            "lat": [20.7],
            "lon": [-103.3],
            "area_m2": [100],
            "price_usd": ["$1,234,567"],
        }
    )
    assert clean_file1(frame).loc[0, "price_usd"] == 1234567.0


def test_clean_file2_converts_mxn_and_drops_source_column():
    frame = pd.DataFrame(
        {
            "property_type": ["house", "apartment"],
            "state": ["Jalisco", "Puebla"],
            "lat": [20.7, None],
            "lon": [-103.3, -98.2],
            "area_m2": [100, 80],
            "price_mxn": [1900000, 950000],
        }
    )
    result = clean_file2(frame)
    assert len(result) == 1
    assert result.loc[0, "price_usd"] == pytest.approx(100000)
    assert "price_mxn" not in result


def test_clean_file2_honours_custom_exchange_rate():
    frame = pd.DataFrame(
        {
            "property_type": ["house"],
            "state": ["Jalisco"],
            "lat": [20.7],
            "lon": [-103.3],
            "area_m2": [100],
            "price_mxn": [200],
        }
    )
    assert clean_file2(frame, mxn_per_usd=20).loc[0, "price_usd"] == 10


def test_clean_file2_rejects_nonpositive_exchange_rate():
    with pytest.raises(ValueError):
        clean_file2(pd.DataFrame({"price_mxn": [100]}), mxn_per_usd=0)


def test_clean_file3_splits_coordinates_and_extracts_state():
    frame = pd.DataFrame(
        {
            "property_type": ["house", "apartment"],
            "place_with_parent_names": [
                "|México|Jalisco|Guadalajara|",
                "|México|Puebla|Puebla|",
            ],
            "lat-lon": ["20.6767,-103.3475", None],
            "area_m2": [100, 80],
            "price_usd": [50000, 40000],
        }
    )
    result = clean_file3(frame)
    assert len(result) == 1
    assert result.loc[0, "state"] == "Jalisco"
    assert result.loc[0, "lat"] == pytest.approx(20.6767)
    assert result.loc[0, "lon"] == pytest.approx(-103.3475)
    assert result.columns.tolist() == COLUMNS


def test_clean_file3_casts_state_to_string():
    frame = pd.DataFrame(
        {
            "property_type": ["house"],
            "place_with_parent_names": ["|México|9|Town|"],
            "lat-lon": ["20,-103"],
            "area_m2": [100],
            "price_usd": [50000],
        }
    )
    assert clean_file3(frame).loc[0, "state"] == "9"


def test_build_dataset_reproduces_processed_export():
    result = build_dataset("data/raw")
    assert result.shape == (1736, 6)
    assert result.columns.tolist() == COLUMNS
    assert result.isna().sum().sum() == 0
    assert result["state"].nunique() == 30
