# Mexico Real Estate Analysis

**1,736 listings reconciled from three inconsistent exports** · area–price **r ≈ 0.586** · median price **≈ $99k**

Are property prices in Mexico driven more by **property size** or by **location**? This project cleans three raw exports of Mexican property listings, combines them into one tidy dataset, and runs an exploratory predictive check using size and location features. It is an analysis portfolio project, **not a valuation tool**.

## Data and cleaning

The raw files in `data/raw/` contain 700 rows each, but use different schemas:

| File | Price column | Location columns |
|---|---|---|
| `mexico-real-estate-1.csv` | `price_usd` text such as `"$67,965.56"` | `state`, `lat`, `lon` |
| `mexico-real-estate-2.csv` | `price_mxn` | `state`, `lat`, `lon` |
| `mexico-real-estate-3.csv` | `price_usd` | `place_with_parent_names`, `lat-lon` |

`src/cleaning.py` extracts the notebook transformations into reusable functions: currency parsing for file 1, fixed **19 MXN/USD** conversion for file 2, and coordinate/state parsing for file 3. The cleaned row counts are **583 + 571 + 582 = 1,736**. The resulting `data/processed/mexico-real-estate-clean.csv` has six columns—`property_type`, `state`, `lat`, `lon`, `area_m2`, `price_usd`—with no missing values and **30 states**.

## Visual findings

![Price versus area, filtered](reports/figures/price_vs_area_filtered.png)

*Price versus area after the notebook's exploratory 5th–90th percentile filters.*

![Price per square metre versus area](reports/figures/price_per_m2_vs_area.png)

*Price per square metre versus area.*

Additional extracted charts are in [`reports/figures/`](reports/figures/), including [`correlation_matrix.png`](reports/figures/correlation_matrix.png) and [`price_per_m2_by_type.png`](reports/figures/price_per_m2_by_type.png).

The area–price relationship is moderately positive but prices vary widely at similar sizes. Prices and areas are right-skewed, and state-level patterns differ. These are descriptive observations, not causal conclusions.

## Modelling check (size vs location)

`src/model.py` performs a **held-out exploratory predictive check**, not a valuation. It uses `train_test_split(test_size=0.2, random_state=42)` and a Ridge pipeline. The full model uses `area_m2`, `lat`, `lon`, and one-hot encoded `property_type` and `state`; the area-only model uses `area_m2`; the baseline predicts the training-set mean price.

Metrics below are from running `python -m src.model` on the committed 1,736-row processed dataset:

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Mean baseline | $53,081 | $67,906 | -0.007 |
| Area only | $38,738 | $53,241 | 0.381 |
| Full size + location | $35,457 | $48,686 | 0.483 |

On this split, adding location and property type improves RMSE beyond area alone (and both beat the mean baseline). This is an in-sample dataset exercise with a single random split; it does **not** establish that location causes prices or that the model should be used to price a property.

## Limitations

- File 2 uses a single fixed **19 MXN/USD** exchange rate; converted prices are approximate.
- Rows with missing coordinates are dropped: approximately **17–18%** of each export.
- The model is an exploratory predictive check, not a causal analysis, appraisal, or valuation service.
- State counts are uneven, and a single held-out split is not a substitute for external validation or temporal testing.

## Tests, CI, and reproduction

The project targets **Python 3.12 or newer** (the previous Python 3.14-only note has been removed). With `uv`, run:

```bash
uv sync
pytest
python -m src.model
```

With pip, the CI-equivalent setup is:

```bash
python -m pip install pandas numpy scikit-learn pytest ruff matplotlib
ruff check .
ruff format --check .
pytest
python -m src.model
```

The GitHub Actions workflow in `.github/workflows/ci.yml` pins Python **3.12**, installs the analysis/test toolchain, runs Ruff lint and formatting checks, runs the test suite, and executes the model script. The suite currently contains **12 tests** covering all three cleaning functions, the 1,736-row integration result, and model metrics.

## Repository structure

```text
Mexico_real_estate_analysis/
├── data/
│   ├── raw/                         # original CSV exports, never edited
│   └── processed/                   # cleaned, combined dataset
├── notebooks/                       # exploratory analysis notebooks
├── reports/
│   └── figures/                     # extracted charts and clean README assets
├── src/
│   ├── __init__.py
│   ├── cleaning.py                  # reusable cleaning functions
│   └── model.py                     # held-out exploratory model comparison
├── tests/
│   ├── test_cleaning.py
│   └── test_model.py
├── .github/
│   ├── dependabot.yml
│   └── workflows/ci.yml
├── LICENSE                          # MIT
├── pyproject.toml
├── uv.lock
└── README.md
```

## Selected exploratory findings

- House and apartment median prices are similar, approximately $98k–$99k.
- Area and price have Pearson correlation approximately **0.586**; this is association, not evidence of causation.
- Latitude and longitude show geographic structure, but simple coordinate correlations alone cannot establish that location is important or unimportant.
- Small state-level samples can make local correlations unstable.
