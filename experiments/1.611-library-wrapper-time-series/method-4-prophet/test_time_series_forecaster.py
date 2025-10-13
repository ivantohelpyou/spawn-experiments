"""
Strategic tests for TimeSeriesForecaster (Prophet wrapper).

Focus: HIGH-RISK areas only
- State management (predict before train)
- DataFrame validation (missing columns, wrong types)
- Date handling (various formats, timezones)
- Edge cases (empty data, single row, negative periods)
- Save/load serialization

Target: 10-15 strategic tests, not 100% coverage
"""

import pandas as pd
import numpy as np
import pytest
import os
import tempfile
from time_series_forecaster import TimeSeriesForecaster


# Test Data Fixtures
@pytest.fixture
def valid_data():
    """Standard valid training data."""
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', periods=100, freq='D')
    values = 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5
    return pd.DataFrame({'ds': dates, 'y': values})


@pytest.fixture
def minimal_data():
    """Minimal valid data (2 rows)."""
    return pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=2, freq='D'),
        'y': [100, 101]
    })


# ==============================================================================
# HIGH-RISK AREA 1: State Management
# ==============================================================================

def test_predict_before_train_raises_error():
    """CRITICAL: Predict before train should raise RuntimeError."""
    forecaster = TimeSeriesForecaster()

    with pytest.raises(RuntimeError, match="not trained|train.*first|no model"):
        forecaster.predict(periods=10)


def test_save_before_train_raises_error():
    """CRITICAL: Save before train should raise RuntimeError."""
    forecaster = TimeSeriesForecaster()

    with pytest.raises(RuntimeError, match="not trained|train.*first|no model"):
        forecaster.save('dummy.pkl')


# ==============================================================================
# HIGH-RISK AREA 2: DataFrame Validation
# ==============================================================================

def test_train_with_missing_ds_column_raises_error():
    """CRITICAL: Missing 'ds' column should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({'date': pd.date_range('2020-01-01', periods=10), 'y': range(10)})

    with pytest.raises(ValueError, match="ds|required column"):
        forecaster.train(data)


def test_train_with_missing_y_column_raises_error():
    """CRITICAL: Missing 'y' column should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({'ds': pd.date_range('2020-01-01', periods=10), 'value': range(10)})

    with pytest.raises(ValueError, match="y|required column"):
        forecaster.train(data)


def test_train_with_non_dataframe_raises_error():
    """CRITICAL: Non-DataFrame input should raise ValueError."""
    forecaster = TimeSeriesForecaster()

    with pytest.raises(ValueError, match="DataFrame|pandas"):
        forecaster.train([1, 2, 3])


def test_train_with_non_datetime_ds_raises_error():
    """CRITICAL: Non-datetime 'ds' column should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({'ds': ['2020-01-01', '2020-01-02'], 'y': [100, 101]})

    with pytest.raises(ValueError, match="datetime|date"):
        forecaster.train(data)


def test_train_with_non_numeric_y_raises_error():
    """CRITICAL: Non-numeric 'y' column should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=10),
        'y': ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j']
    })

    with pytest.raises(ValueError, match="numeric"):
        forecaster.train(data)


# ==============================================================================
# HIGH-RISK AREA 3: Edge Cases
# ==============================================================================

def test_train_with_empty_data_raises_error():
    """CRITICAL: Empty DataFrame should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({'ds': [], 'y': []})

    with pytest.raises(ValueError, match="empty|insufficient|at least 2"):
        forecaster.train(data)


def test_train_with_single_row_raises_error():
    """CRITICAL: Single row should raise ValueError (Prophet needs >= 2)."""
    forecaster = TimeSeriesForecaster()
    data = pd.DataFrame({
        'ds': [pd.Timestamp('2020-01-01')],
        'y': [100]
    })

    with pytest.raises(ValueError, match="(?i)at least 2|insufficient"):
        forecaster.train(data)


def test_train_with_minimal_data_succeeds(minimal_data):
    """EDGE: Minimal valid data (2 rows) should train successfully."""
    forecaster = TimeSeriesForecaster()
    metrics = forecaster.train(minimal_data)

    assert metrics is not None
    assert 'n_samples' in metrics
    assert metrics['n_samples'] == 2


def test_predict_with_negative_periods_raises_error(valid_data):
    """CRITICAL: Negative periods should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    forecaster.train(valid_data)

    with pytest.raises(ValueError, match="period|positive|at least 1"):
        forecaster.predict(periods=-5)


def test_predict_with_zero_periods_raises_error(valid_data):
    """CRITICAL: Zero periods should raise ValueError."""
    forecaster = TimeSeriesForecaster()
    forecaster.train(valid_data)

    with pytest.raises(ValueError, match="period|positive|at least 1"):
        forecaster.predict(periods=0)


# ==============================================================================
# HIGH-RISK AREA 4: Save/Load Serialization
# ==============================================================================

def test_save_and_load_produces_consistent_predictions(valid_data):
    """CRITICAL: Loaded model should produce consistent predictions."""
    # Train original model
    forecaster1 = TimeSeriesForecaster()
    forecaster1.train(valid_data)

    # Save and load
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp:
        tmp_path = tmp.name

    try:
        forecaster1.save(tmp_path)
        forecaster2 = TimeSeriesForecaster.load(tmp_path)

        # Both models should be able to predict
        pred1 = forecaster1.predict(periods=10)
        pred2 = forecaster2.predict(periods=10)

        # Check structure is identical
        assert pred1.shape == pred2.shape
        assert list(pred1.columns) == list(pred2.columns)
        assert len(pred1) == 10
        assert len(pred2) == 10

        # Check dates are identical
        pd.testing.assert_series_equal(pred1['ds'], pred2['ds'])

        # Check predictions are in similar range (Prophet has some stochasticity)
        # Predictions should be within 10% of each other
        assert np.allclose(pred1['yhat'].values, pred2['yhat'].values, rtol=0.1)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_load_nonexistent_file_raises_error():
    """CRITICAL: Loading non-existent file should raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        TimeSeriesForecaster.load('/nonexistent/path/model.pkl')


# ==============================================================================
# HAPPY PATH: Basic Functionality
# ==============================================================================

def test_train_returns_expected_metrics(valid_data):
    """Basic happy path: train returns expected metrics structure."""
    forecaster = TimeSeriesForecaster()
    metrics = forecaster.train(valid_data)

    assert isinstance(metrics, dict)
    assert 'n_samples' in metrics
    assert 'start_date' in metrics
    assert 'end_date' in metrics
    assert metrics['n_samples'] == 100


def test_predict_returns_expected_columns(valid_data):
    """Basic happy path: predict returns DataFrame with required columns."""
    forecaster = TimeSeriesForecaster()
    forecaster.train(valid_data)
    result = forecaster.predict(periods=10)

    assert isinstance(result, pd.DataFrame)
    assert 'ds' in result.columns
    assert 'yhat' in result.columns
    assert 'yhat_lower' in result.columns
    assert 'yhat_upper' in result.columns
    assert len(result) == 10


def test_predict_with_different_freq(valid_data):
    """Happy path: predict with different frequency parameter."""
    forecaster = TimeSeriesForecaster()
    forecaster.train(valid_data)
    result = forecaster.predict(periods=5, freq='W')

    assert len(result) == 5
    # Check that dates are weekly spaced
    date_diffs = result['ds'].diff().dropna()
    assert all(date_diffs == pd.Timedelta(days=7))
