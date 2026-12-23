"""Cleaning functions for the three Mexico real-estate CSV exports."""

from pathlib import Path

import pandas as pd

COLUMNS = ["property_type", "state", "lat", "lon", "area_m2", "price_usd"]


def clean_file1(df: pd.DataFrame) -> pd.DataFrame:
    """Clean export 1: parse formatted USD text and remove incomplete rows."""
    cleaned = df.dropna().assign(
        price_usd=lambda frame: (
            frame["price_usd"]
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .astype(float)
        )
    )
    return cleaned[COLUMNS].copy()


def clean_file2(df: pd.DataFrame, mxn_per_usd: float = 19) -> pd.DataFrame:
    """Clean export 2 by converting MXN prices at a fixed exchange rate."""
    if mxn_per_usd <= 0:
        raise ValueError("mxn_per_usd must be positive")
    cleaned = (
        df.assign(price_usd=lambda frame: frame["price_mxn"].div(mxn_per_usd))
        .drop(columns=["price_mxn"])
        .dropna()
    )
    return cleaned[COLUMNS].copy()


def clean_file3(df: pd.DataFrame) -> pd.DataFrame:
    """Clean export 3 by splitting coordinates and extracting the state path."""
    cleaned = df.dropna().assign(
        lat=lambda frame: frame["lat-lon"].str.split(",").str[0].astype(float),
        lon=lambda frame: frame["lat-lon"].str.split(",").str[1].astype(float),
        state=lambda frame: (
            frame["place_with_parent_names"].str.split("|").str[2].astype(str)
        ),
    )
    return cleaned[COLUMNS].copy()


def build_dataset(raw_dir: str | Path) -> pd.DataFrame:
    """Read, clean, and concatenate the three raw exports."""
    raw_path = Path(raw_dir)
    cleaned = [
        clean_file1(pd.read_csv(raw_path / "mexico-real-estate-1.csv")),
        clean_file2(pd.read_csv(raw_path / "mexico-real-estate-2.csv")),
        clean_file3(pd.read_csv(raw_path / "mexico-real-estate-3.csv")),
    ]
    return pd.concat(cleaned, ignore_index=True)[COLUMNS]
