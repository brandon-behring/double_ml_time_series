"""Tests for FRED data loader.

Tests cover:
1. Synthetic data generation (no API required)
2. Data structure and metadata
3. Frequency conversion
4. Integration with DML
"""

import csv
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from numpy.testing import assert_allclose

from dml_ts.data.fred_loader import (
    MACRO_CONTROL_SETS,
    STANDARD_MACRO_SERIES,
    FREDLoader,
    FREDSeries,
    MacroControlsResult,
    create_synthetic_fred_data,
)

pytestmark = pytest.mark.tier2


@pytest.mark.parametrize(
    ("frequency", "offset", "year_periods"),
    [("W", "W", 52), ("M", "ME", 12), ("Q", "QE", 4), ("A", "YE", 1)],
)
def test_macro_controls_year_over_year_uses_target_frequency(
    tmp_path, monkeypatch, frequency, offset, year_periods
):
    dates = pd.date_range("2019-01-01", periods=year_periods + 5, freq=offset)
    levels = pd.Series(100 * 1.01 ** np.arange(len(dates)), index=dates)
    source = FREDSeries("GDP", "test", "", frequency, "index", levels)
    loader = FREDLoader(cache_dir=tmp_path)
    monkeypatch.setattr(loader, "get_multiple_series", lambda *args: {"GDP": source})
    result = loader.get_macro_controls(
        str(dates[0].date()),
        str(dates[-1].date()),
        frequency=frequency,
        transforms={"GDP": "pct_change_yoy"},
    )
    assert result.data.index.equals(dates[year_periods:])
    np.testing.assert_allclose(result.data["GDP"], 100 * (1.01**year_periods - 1))


@pytest.mark.parametrize(
    ("alias", "year_periods"), [("MS", 12), ("ME", 12), ("QS", 4), ("QE", 4), ("YS", 1), ("YE", 1)]
)
def test_year_over_year_accepts_the_start_and_end_aliases(
    tmp_path, monkeypatch, alias, year_periods
):
    """These aliases pass through the resampling step and were served before the change.

    The first version of the calendar-anniversary change looked the frequency up in a table
    of four letters and raised ``KeyError('MS')``.
    """
    dates = pd.date_range("2019-01-01", periods=year_periods + 5, freq=alias)
    levels = pd.Series(100 * 1.01 ** np.arange(len(dates)), index=dates)
    source = FREDSeries("GDP", "test", "", alias, "index", levels)
    loader = FREDLoader(cache_dir=tmp_path)
    monkeypatch.setattr(loader, "get_multiple_series", lambda *args: {"GDP": source})
    result = loader.get_macro_controls(
        str(dates[0].date()),
        str(dates[-1].date()),
        frequency=alias,
        transforms={"GDP": "pct_change_yoy"},
    )
    assert result.data.index.equals(dates[year_periods:])
    np.testing.assert_allclose(result.data["GDP"], 100 * (1.01**year_periods - 1))


@pytest.mark.parametrize("frequency", ["B", "2W"])
def test_year_over_year_refuses_a_frequency_without_a_year_length(tmp_path, monkeypatch, frequency):
    """Twelve rows back is not a year for business days; the level transform still works."""
    dates = pd.date_range("2019-01-01", "2021-03-01", freq="D")
    levels = pd.Series(np.arange(len(dates)) + 100.0, index=dates)
    source = FREDSeries("GDP", "test", "", "D", "index", levels)
    loader = FREDLoader(cache_dir=tmp_path)
    monkeypatch.setattr(loader, "get_multiple_series", lambda *args: {"GDP": source})
    with pytest.raises(ValueError, match=f"pct_change_yoy needs a frequency .* got '{frequency}'"):
        loader.get_macro_controls(
            "2019-01-01", "2021-03-01", frequency=frequency, transforms={"GDP": "pct_change_yoy"}
        )
    levels_only = loader.get_macro_controls(
        "2019-01-01", "2021-03-01", frequency=frequency, transforms={"GDP": "level"}
    )
    assert len(levels_only.data) > 50


def test_daily_year_over_year_follows_calendar_across_leap_year(tmp_path, monkeypatch):
    dates = pd.date_range("2019-01-01", "2021-03-01", freq="D")
    levels = pd.Series(np.arange(len(dates)) + 100.0, index=dates)
    source = FREDSeries("GDP", "test", "", "D", "index", levels)
    loader = FREDLoader(cache_dir=tmp_path)
    monkeypatch.setattr(loader, "get_multiple_series", lambda *args: {"GDP": source})
    result = loader.get_macro_controls(
        "2019-01-01", "2021-03-01", frequency="D", transforms={"GDP": "pct_change_yoy"}
    )
    for today, anniversary in [("2020-02-29", "2019-02-28"), ("2021-02-28", "2020-02-28")]:
        assert result.data.loc[today, "GDP"] == pytest.approx(
            100 * (levels[today] / levels[anniversary] - 1)
        )


# ============================================================================
# Synthetic Data Tests (No API Required)
# ============================================================================


class TestSyntheticFREDData:
    """Tests for synthetic FRED data generation."""

    def test_create_synthetic_data_basic(self):
        """Test basic synthetic data creation."""
        result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2020-12-31",
            seed=42,
        )

        assert isinstance(result, MacroControlsResult)
        assert isinstance(result.data, pd.DataFrame)

    def test_synthetic_data_columns(self):
        """Test that synthetic data has expected columns."""
        result = create_synthetic_fred_data(seed=42)

        expected_cols = ["GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS"]
        assert list(result.data.columns) == expected_cols

    def test_synthetic_data_shape(self):
        """Test synthetic data has correct shape."""
        result = create_synthetic_fred_data(
            start_date="2020-01-01",
            end_date="2020-12-31",
            frequency="M",
            seed=42,
        )

        # 12 months in 2020
        assert result.data.shape[0] == 12
        assert result.data.shape[1] == 4

    def test_synthetic_data_reproducibility(self):
        """Test that same seed produces same data."""
        result1 = create_synthetic_fred_data(seed=42)
        result2 = create_synthetic_fred_data(seed=42)

        pd.testing.assert_frame_equal(result1.data, result2.data)

    def test_synthetic_data_different_seeds(self):
        """Test that different seeds produce different data."""
        result1 = create_synthetic_fred_data(seed=42)
        result2 = create_synthetic_fred_data(seed=123)

        assert not result1.data.equals(result2.data)

    def test_synthetic_data_quarterly(self):
        """Test synthetic data at quarterly frequency."""
        result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2020-12-31",
            frequency="Q",
            seed=42,
        )

        # 6 years * 4 quarters = 24
        assert result.data.shape[0] == 24

    def test_synthetic_data_no_nans(self):
        """Test that synthetic data has no missing values."""
        result = create_synthetic_fred_data(seed=42)

        assert not result.data.isna().any().any()

    def test_synthetic_data_metadata(self):
        """Test that metadata is populated."""
        result = create_synthetic_fred_data(seed=42)

        assert len(result.metadata) == 4
        assert "GDPC1" in result.metadata
        assert "name" in result.metadata["GDPC1"]

    def test_synthetic_data_missing_pct(self):
        """Test that missing_pct is all zeros for synthetic data."""
        result = create_synthetic_fred_data(seed=42)

        for _series_id, pct in result.missing_pct.items():
            assert pct == 0.0

    def test_synthetic_gdp_reasonable_range(self):
        """Test that synthetic GDP growth is in reasonable range."""
        result = create_synthetic_fred_data(seed=42)

        gdp = result.data["GDPC1"]
        assert gdp.mean() > 0  # Positive average growth
        assert gdp.mean() < 10  # Not crazy high
        assert gdp.std() > 0  # Has variation

    def test_synthetic_unemployment_bounded(self):
        """Test that unemployment is bounded to reasonable range."""
        result = create_synthetic_fred_data(seed=42)

        unrate = result.data["UNRATE"]
        assert unrate.min() >= 2.0
        assert unrate.max() <= 15.0

    def test_synthetic_fed_rate_bounded(self):
        """Test that fed funds rate is non-negative and bounded."""
        result = create_synthetic_fred_data(seed=42)

        fedrate = result.data["FEDFUNDS"]
        assert fedrate.min() >= 0.0
        assert fedrate.max() <= 10.0


# ============================================================================
# FRED Loader Configuration Tests
# ============================================================================


class TestFREDLoaderConfig:
    """Tests for FREDLoader configuration."""

    def test_standard_macro_series_defined(self):
        """Test that standard series dictionary is populated."""
        assert len(STANDARD_MACRO_SERIES) > 0
        assert "GDP" in STANDARD_MACRO_SERIES
        assert "CPIAUCSL" in STANDARD_MACRO_SERIES

    def test_macro_control_sets_defined(self):
        """Test that control sets are defined."""
        assert "basic" in MACRO_CONTROL_SETS
        assert "comprehensive" in MACRO_CONTROL_SETS
        assert "financial" in MACRO_CONTROL_SETS

    def test_basic_set_has_required_series(self):
        """Test basic control set has essential series."""
        basic = MACRO_CONTROL_SETS["basic"]
        assert "GDPC1" in basic or "GDP" in basic
        assert "CPIAUCSL" in basic
        assert "UNRATE" in basic

    def test_loader_init_no_explicit_api_key(self):
        """Test loader initializes and may use env var."""
        import os

        # Save original env var if exists
        original_key = os.environ.get("FRED_API_KEY")

        # Test with env var cleared
        if "FRED_API_KEY" in os.environ:
            del os.environ["FRED_API_KEY"]

        try:
            loader = FREDLoader(api_key=None)
            assert loader.api_key is None
        finally:
            # Restore original env var
            if original_key is not None:
                os.environ["FRED_API_KEY"] = original_key

    def test_loader_cache_dir_created(self, tmp_path):
        """Test loader creates cache directory."""
        cache_dir = tmp_path / "fred_cache"
        loader = FREDLoader(cache_dir=cache_dir)

        assert loader.cache_dir.exists()

    def test_list_available_series(self):
        """Test listing available series."""
        series = FREDLoader.list_available_series()

        assert isinstance(series, dict)
        assert len(series) > 0
        assert "GDP" in series

    def test_list_control_sets(self):
        """Test listing control sets."""
        sets = FREDLoader.list_control_sets()

        assert isinstance(sets, dict)
        assert "basic" in sets


# ============================================================================
# MacroControlsResult Tests
# ============================================================================


class TestMacroControlsResult:
    """Tests for MacroControlsResult dataclass."""

    def test_result_attributes(self):
        """Test that result has all expected attributes."""
        result = create_synthetic_fred_data(seed=42)

        assert hasattr(result, "data")
        assert hasattr(result, "metadata")
        assert hasattr(result, "start_date")
        assert hasattr(result, "end_date")
        assert hasattr(result, "frequency")
        assert hasattr(result, "missing_pct")

    def test_result_data_is_dataframe(self):
        """Test that data is a DataFrame."""
        result = create_synthetic_fred_data(seed=42)

        assert isinstance(result.data, pd.DataFrame)

    def test_result_metadata_is_dict(self):
        """Test that metadata is a dictionary."""
        result = create_synthetic_fred_data(seed=42)

        assert isinstance(result.metadata, dict)


# ============================================================================
# Integration Tests
# ============================================================================


class TestFREDDMLIntegration:
    """Tests for integration between FRED data and DML."""

    def test_synthetic_data_usable_as_controls(self):
        """Test that synthetic data can be used as DML controls."""
        result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2020-12-31",
            seed=42,
        )

        # Convert to numpy for DML
        X_macro = result.data.values

        assert X_macro.shape[0] > 0
        assert X_macro.shape[1] == 4
        assert not np.isnan(X_macro).any()

    def test_synthetic_data_with_temporal_plr_dml(self):
        """Test synthetic FRED data with TemporalPLRDML."""
        from dml_ts.dml import TemporalPLRDML

        # Get synthetic macro data
        fred_result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2020-12-31",
            seed=42,
        )

        n = len(fred_result.data)
        X_macro = fred_result.data.values

        # Generate synthetic outcome and treatment
        rng = np.random.default_rng(42)
        T = 0.5 * X_macro[:, 0] + rng.standard_normal(n)  # Correlated with GDP
        Y = 2.0 * T + X_macro[:, 2] + rng.standard_normal(n)  # Effect + unemployment

        # Fit TemporalPLRDML
        model = TemporalPLRDML(
            n_lags=1,
            model_y="ridge",
            model_t="ridge",
            random_state=42,
        )
        result = model.fit(Y, T, X_macro)

        # Should estimate effect close to 2.0
        assert abs(result.theta - 2.0) < 1.0  # Within 1.0 of true effect

    def test_date_alignment(self):
        """Test that date index is properly aligned."""
        result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2015-12-31",
            frequency="M",
            seed=42,
        )

        # Check date index
        assert result.data.index[0].year == 2015
        assert result.data.index[0].month == 1
        assert result.data.index[-1].year == 2015
        assert result.data.index[-1].month == 12


# ============================================================================
# Edge Case Tests
# ============================================================================


class TestEdgeCases:
    """Tests for edge cases."""

    def test_short_date_range(self):
        """Test with very short date range."""
        result = create_synthetic_fred_data(
            start_date="2020-01-01",
            end_date="2020-03-31",
            frequency="M",
            seed=42,
        )

        assert result.data.shape[0] == 3

    def test_annual_frequency(self):
        """Test annual frequency."""
        result = create_synthetic_fred_data(
            start_date="2015-01-01",
            end_date="2020-12-31",
            frequency="A",
            seed=42,
        )

        # 6 years
        assert result.data.shape[0] == 6

    def test_weekly_frequency(self):
        """Test weekly frequency."""
        result = create_synthetic_fred_data(
            start_date="2020-01-01",
            end_date="2020-03-31",
            frequency="W",
            seed=42,
        )

        # Approximately 13 weeks in Q1
        assert 12 <= result.data.shape[0] <= 14


# ============================================================================
# A lower-frequency series in a higher-frequency frame (#62)
# ============================================================================

# Real observations of the "basic" set (GDPC1 quarterly; CPIAUCSL, UNRATE and FEDFUNDS
# monthly), 2017-01 to 2021-12, fetched from FRED on 2026-11-28 with
# FREDLoader.get_series. The four series are published by the BEA, the BLS and the Federal
# Reserve Board and are in the public domain.
STORED = Path(__file__).resolve().parents[1] / "fixtures" / "fred_basic_2017_2021.csv"


def _stored_observations():
    """The fixture as {series_id: {date string: value}}, read without pandas."""
    table: dict[str, dict[str, float]] = {}
    frequency: dict[str, str] = {}
    with STORED.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            table.setdefault(row["series_id"], {})[row["date"]] = float(row["value"])
            frequency[row["series_id"]] = row["frequency"]
    return table, frequency


def _serve_stored(loader, monkeypatch, label_frequency=True, empty=()):
    """Make the loader read the fixture, in the date range it asks for, and record the asks."""
    table, frequency = _stored_observations()
    asked = []

    def fetch(series_ids, start_date, end_date, use_cache=True):
        asked.append((start_date, end_date))
        out = {}
        for series_id in series_ids:
            data = pd.Series(table[series_id])
            data.index = pd.DatetimeIndex(data.index)
            data = data.loc[start_date:end_date]
            if series_id in empty:
                data = data * np.nan
            out[series_id] = FREDSeries(
                series_id=series_id,
                name=series_id,
                description="",
                # A series read from the loader's cache carries no frequency.
                frequency=frequency[series_id] if label_frequency else "unknown",
                units="",
                data=data,
            )
        return out

    monkeypatch.setattr(loader, "get_multiple_series", fetch)
    return table, asked


@pytest.mark.parametrize("label_frequency", [True, False])
def test_the_default_monthly_call_returns_every_month_of_stored_fred_data(
    tmp_path, monkeypatch, label_frequency
):
    """Quarterly GDP in a monthly frame: under pandas 3 this call returned no row at all.

    The quarterly series was resampled to months first, which left two months of three
    empty, and the percentage change of a month against an empty month is missing.
    """
    loader = FREDLoader(api_key="unused", cache_dir=tmp_path)
    table, asked = _serve_stored(loader, monkeypatch, label_frequency)

    result = loader.get_macro_controls("2020-01-01", "2021-12-31")

    data = result.data
    assert list(data.columns) == ["GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS"]
    assert len(data) == 24
    assert (result.start_date, result.end_date) == ("2020-01-31", "2021-12-31")
    assert result.missing_pct == {"GDPC1": 0.0, "CPIAUCSL": 0.0, "UNRATE": 0.0, "FEDFUNDS": 0.0}
    # Two more years are asked for, so that the first rows have something to compare with.
    assert asked == [("2018-01-01", "2021-12-31")]

    gdp, cpi = table["GDPC1"], table["CPIAUCSL"]
    q1_2020 = (gdp["2020-01-01"] / gdp["2019-10-01"] - 1) * 100
    q2_2020 = (gdp["2020-04-01"] / gdp["2020-01-01"] - 1) * 100
    q4_2021 = (gdp["2021-10-01"] / gdp["2021-07-01"] - 1) * 100
    # A quarter's growth is in each of its three months.
    assert_allclose(data["GDPC1"].loc["2020-01-31":"2020-03-31"], [q1_2020] * 3, rtol=1e-12)
    assert_allclose(data["GDPC1"].loc["2020-04-30":"2020-06-30"], [q2_2020] * 3, rtol=1e-12)
    assert_allclose(data["GDPC1"].loc["2021-10-31":"2021-12-31"], [q4_2021] * 3, rtol=1e-12)
    assert q2_2020 < -7.0  # the second quarter of 2020, not annualized
    # Year over year for the monthly price index, levels for the two rates.
    assert_allclose(
        data["CPIAUCSL"].loc["2020-04-30"],
        (cpi["2020-04-01"] / cpi["2019-04-01"] - 1) * 100,
        rtol=1e-12,
    )
    assert data["UNRATE"].loc["2020-04-30"] == table["UNRATE"]["2020-04-01"] == 14.8
    assert data["FEDFUNDS"].loc["2021-12-31"] == table["FEDFUNDS"]["2021-12-01"]


def test_a_quarterly_frame_of_the_same_data_is_converted_first_as_before(tmp_path, monkeypatch):
    """Monthly series in a quarterly frame are averaged, then transformed at quarters."""
    loader = FREDLoader(api_key="unused", cache_dir=tmp_path)
    table, _ = _serve_stored(loader, monkeypatch)

    data = loader.get_macro_controls("2020-01-01", "2021-12-31", frequency="Q").data

    assert len(data) == 8
    rate = table["UNRATE"]
    assert_allclose(
        data["UNRATE"].loc["2020-06-30"],
        (rate["2020-04-01"] + rate["2020-05-01"] + rate["2020-06-01"]) / 3,
        rtol=1e-12,
    )
    gdp = table["GDPC1"]
    assert_allclose(
        data["GDPC1"].loc["2020-06-30"], (gdp["2020-04-01"] / gdp["2020-01-01"] - 1) * 100
    )


def test_a_frame_without_any_complete_row_is_refused_and_names_the_series(tmp_path, monkeypatch):
    loader = FREDLoader(api_key="unused", cache_dir=tmp_path)
    _serve_stored(loader, monkeypatch, empty=("GDPC1",))

    with pytest.raises(ValueError, match="No macro controls are left .* GDPC1 has no value"):
        loader.get_macro_controls("2020-01-01", "2021-12-31")


def _served(loader, monkeypatch, **series):
    sources = {
        name: FREDSeries(name, name, "", frequency, "", data)
        for name, (frequency, data) in series.items()
    }
    monkeypatch.setattr(loader, "get_multiple_series", lambda *args: sources)


def test_a_weekly_series_in_a_daily_frame_keeps_its_weekly_year_over_year(tmp_path, monkeypatch):
    """Converted to days first, the weekly series was empty on six days of seven.

    Its year-over-year change was then taken against days that held nothing, and the frame
    had no complete row (the second case of the comment on #62).
    """
    weeks = pd.date_range("2018-01-03", periods=160, freq="W-WED")
    weekly = pd.Series(100 * 1.002 ** np.arange(160), index=weeks)
    days = pd.date_range("2018-01-01", "2021-01-31", freq="D")
    daily = pd.Series(np.linspace(10.0, 20.0, len(days)), index=days)
    loader = FREDLoader(api_key="unused", cache_dir=tmp_path)
    _served(loader, monkeypatch, LOANS=("W", weekly), VOL=("D", daily))

    data = loader.get_macro_controls(
        "2020-01-01",
        "2020-12-31",
        series_set="none",
        custom_series=["LOANS", "VOL"],
        frequency="D",
        transforms={"LOANS": "pct_change_yoy", "VOL": "level"},
    ).data

    assert len(data) == 366
    # 52 weekly periods back, and the same value on each day of the week it describes.
    expected = (1.002**52 - 1) * 100
    assert_allclose(data["LOANS"], expected, rtol=1e-9)


def test_a_monthly_series_in_a_weekly_frame_is_compared_month_with_month(tmp_path, monkeypatch):
    """The third case of the comment on #62: a monthly source asked for by week."""
    months = pd.date_range("2017-01-01", periods=60, freq="MS")
    monthly = pd.Series(100 * 1.01 ** np.arange(60), index=months)
    loader = FREDLoader(api_key="unused", cache_dir=tmp_path)
    _served(loader, monkeypatch, PRICES=("M", monthly))

    data = loader.get_macro_controls(
        "2020-01-01",
        "2020-12-31",
        series_set="none",
        custom_series=["PRICES"],
        frequency="W",
        transforms={"PRICES": "pct_change_yoy"},
    ).data

    assert len(data) == 52
    assert_allclose(data["PRICES"], (1.01**12 - 1) * 100, rtol=1e-9)
