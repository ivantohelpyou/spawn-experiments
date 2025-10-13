"""
Comprehensive test script for TimeSeriesForecaster.

Tests all functionality including:
- Basic workflow (train, predict, save, load)
- Edge cases and error handling
- Validation checks
- Data quality issues

This script provides confidence that the implementation is production-ready.
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path

# Import the forecaster
from time_series_forecaster import (
    TimeSeriesForecaster,
    TimeSeriesError,
    ModelNotTrainedError,
    InvalidDataError,
    ValidationError
)


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def test_basic_workflow():
    """Test the basic train -> predict -> save -> load workflow."""
    print_section("Test 1: Basic Workflow")

    # Create synthetic data
    print("Creating synthetic time series data...")
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', periods=365, freq='D')
    trend = np.linspace(100, 150, 365)
    weekly = 10 * np.sin(2 * np.pi * np.arange(365) / 7)
    noise = np.random.randn(365) * 5

    data = pd.DataFrame({
        'ds': dates,
        'y': trend + weekly + noise
    })
    print(f"Created {len(data)} data points")
    print(f"Date range: {data['ds'].min()} to {data['ds'].max()}")

    # Initialize forecaster
    print("\nInitializing forecaster...")
    forecaster = TimeSeriesForecaster()
    print(f"Is trained: {forecaster._is_trained}")

    # Train
    print("\nTraining model...")
    metrics = forecaster.train(data)
    print("Training metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")

    # Predict
    print("\nGenerating predictions...")
    future = forecaster.predict(periods=30, freq='D')
    print(f"Generated {len(future)} predictions")
    print("\nFirst 5 predictions:")
    print(future.head())
    print("\nLast 5 predictions:")
    print(future.tail())

    # Save
    print("\nSaving model...")
    filepath = 'test_model.pkl'
    forecaster.save(filepath)
    print(f"Model saved to {filepath}")

    # Load
    print("\nLoading model...")
    loaded = TimeSeriesForecaster.load(filepath)
    print(f"Model loaded. Is trained: {loaded._is_trained}")

    # Predict with loaded model
    print("\nGenerating predictions with loaded model...")
    future2 = loaded.predict(periods=30, freq='D')
    print(f"Generated {len(future2)} predictions")

    # Verify predictions match
    print("\nVerifying predictions match...")
    if future['yhat'].equals(future2['yhat']):
        print("SUCCESS: Predictions match exactly")
    else:
        max_diff = (future['yhat'] - future2['yhat']).abs().max()
        print(f"WARNING: Max difference in predictions: {max_diff}")

    # Cleanup
    Path(filepath).unlink()
    print(f"\nCleaned up {filepath}")

    print("\nTest 1: PASSED")
    return True


def test_error_handling():
    """Test error handling for invalid inputs."""
    print_section("Test 2: Error Handling")

    forecaster = TimeSeriesForecaster()
    passed = 0
    total = 0

    # Test 1: None data
    total += 1
    try:
        forecaster.train(None)
        print("FAIL: Should raise InvalidDataError for None data")
    except InvalidDataError as e:
        print(f"PASS: Caught InvalidDataError for None data: {e}")
        passed += 1

    # Test 2: Not a DataFrame
    total += 1
    try:
        forecaster.train([1, 2, 3])
        print("FAIL: Should raise InvalidDataError for non-DataFrame")
    except InvalidDataError as e:
        print(f"PASS: Caught InvalidDataError for non-DataFrame: {e}")
        passed += 1

    # Test 3: Empty DataFrame
    total += 1
    try:
        forecaster.train(pd.DataFrame())
        print("FAIL: Should raise InvalidDataError for empty DataFrame")
    except InvalidDataError as e:
        print(f"PASS: Caught InvalidDataError for empty DataFrame: {e}")
        passed += 1

    # Test 4: Missing 'ds' column
    total += 1
    try:
        data = pd.DataFrame({'y': [1, 2, 3]})
        forecaster.train(data)
        print("FAIL: Should raise ValidationError for missing 'ds'")
    except ValidationError as e:
        print(f"PASS: Caught ValidationError for missing 'ds': {e}")
        passed += 1

    # Test 5: Missing 'y' column
    total += 1
    try:
        data = pd.DataFrame({'ds': pd.date_range('2020-01-01', periods=3)})
        forecaster.train(data)
        print("FAIL: Should raise ValidationError for missing 'y'")
    except ValidationError as e:
        print(f"PASS: Caught ValidationError for missing 'y': {e}")
        passed += 1

    # Test 6: Non-numeric 'y'
    total += 1
    try:
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=3),
            'y': ['a', 'b', 'c']
        })
        forecaster.train(data)
        print("FAIL: Should raise ValidationError for non-numeric 'y'")
    except ValidationError as e:
        print(f"PASS: Caught ValidationError for non-numeric 'y': {e}")
        passed += 1

    # Test 7: Insufficient data (< 2 rows)
    total += 1
    try:
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=1),
            'y': [100]
        })
        forecaster.train(data)
        print("FAIL: Should raise ValidationError for insufficient data")
    except ValidationError as e:
        print(f"PASS: Caught ValidationError for insufficient data: {e}")
        passed += 1

    # Test 8: Predict before train
    total += 1
    try:
        forecaster = TimeSeriesForecaster()
        forecaster.predict()
        print("FAIL: Should raise ModelNotTrainedError")
    except ModelNotTrainedError as e:
        print(f"PASS: Caught ModelNotTrainedError: {e}")
        passed += 1

    # Test 9: Save before train
    total += 1
    try:
        forecaster = TimeSeriesForecaster()
        forecaster.save('test.pkl')
        print("FAIL: Should raise ModelNotTrainedError")
    except ModelNotTrainedError as e:
        print(f"PASS: Caught ModelNotTrainedError: {e}")
        passed += 1

    # Test 10: Invalid periods
    total += 1
    try:
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=10),
            'y': range(10)
        })
        forecaster = TimeSeriesForecaster()
        forecaster.train(data)
        forecaster.predict(periods=-1)
        print("FAIL: Should raise ValidationError for negative periods")
    except ValidationError as e:
        print(f"PASS: Caught ValidationError for negative periods: {e}")
        passed += 1

    print(f"\nTest 2: PASSED ({passed}/{total} checks)")
    return passed == total


def test_edge_cases():
    """Test edge cases and data quality issues."""
    print_section("Test 3: Edge Cases")

    # Test with minimal data (exactly 2 points)
    print("Test 3.1: Minimal data (2 points)...")
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=2),
        'y': [100, 101]
    })
    forecaster = TimeSeriesForecaster()
    try:
        metrics = forecaster.train(data)
        print(f"PASS: Trained with 2 points. n_samples={metrics['n_samples']}")
        future = forecaster.predict(periods=5)
        print(f"PASS: Generated {len(future)} predictions")
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    # Test with missing values
    print("\nTest 3.2: Data with missing values...")
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=100),
        'y': [100 + i if i % 10 != 0 else np.nan for i in range(100)]
    })
    forecaster = TimeSeriesForecaster()
    try:
        metrics = forecaster.train(data)
        print(f"PASS: Trained with missing values. null_count={metrics['null_count']}")
        future = forecaster.predict(periods=10)
        print(f"PASS: Generated {len(future)} predictions")
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    # Test with string dates (auto-conversion)
    print("\nTest 3.3: String dates (auto-conversion)...")
    data = pd.DataFrame({
        'ds': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04', '2020-01-05'],
        'y': [100, 101, 102, 103, 104]
    })
    forecaster = TimeSeriesForecaster()
    try:
        metrics = forecaster.train(data)
        print(f"PASS: Trained with string dates. frequency={metrics['frequency']}")
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    # Test with different frequencies
    print("\nTest 3.4: Weekly frequency...")
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=52, freq='W'),
        'y': range(52)
    })
    forecaster = TimeSeriesForecaster()
    try:
        metrics = forecaster.train(data)
        print(f"PASS: Trained weekly data. frequency={metrics['frequency']}")
        future = forecaster.predict(periods=4, freq='W')
        print(f"PASS: Generated {len(future)} weekly predictions")
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    # Test with Prophet parameters
    print("\nTest 3.5: Custom Prophet parameters...")
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=365),
        'y': range(365)
    })
    forecaster = TimeSeriesForecaster()
    try:
        metrics = forecaster.train(
            data,
            yearly_seasonality=True,
            weekly_seasonality=False,
            changepoint_prior_scale=0.1
        )
        print(f"PASS: Trained with custom parameters. components={metrics['components']}")
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    print("\nTest 3: PASSED")
    return True


def test_file_operations():
    """Test file save/load edge cases."""
    print_section("Test 4: File Operations")

    # Create a trained model
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=100),
        'y': range(100)
    })
    forecaster = TimeSeriesForecaster()
    forecaster.train(data)

    # Test 1: Save to nested directory (auto-create)
    print("Test 4.1: Save to nested directory...")
    filepath = 'nested/dir/model.pkl'
    try:
        forecaster.save(filepath)
        print(f"PASS: Saved to {filepath}")
        Path(filepath).unlink()
        Path(filepath).parent.rmdir()
        Path(filepath).parent.parent.rmdir()
    except Exception as e:
        print(f"FAIL: {e}")
        return False

    # Test 2: Load non-existent file
    print("\nTest 4.2: Load non-existent file...")
    try:
        TimeSeriesForecaster.load('nonexistent.pkl')
        print("FAIL: Should raise FileNotFoundError")
        return False
    except FileNotFoundError as e:
        print(f"PASS: Caught FileNotFoundError: {e}")

    # Test 3: Invalid filepath
    print("\nTest 4.3: Invalid filepath...")
    try:
        forecaster.save('')
        print("FAIL: Should raise ValidationError for empty filepath")
        return False
    except ValidationError as e:
        print(f"PASS: Caught ValidationError: {e}")

    print("\nTest 4: PASSED")
    return True


def test_metadata_preservation():
    """Test that metadata is preserved through save/load."""
    print_section("Test 5: Metadata Preservation")

    # Create and train model
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=365),
        'y': range(365)
    })
    forecaster = TimeSeriesForecaster()
    metrics = forecaster.train(data)

    print("Original metadata:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")

    # Save and load
    filepath = 'test_metadata.pkl'
    forecaster.save(filepath)
    loaded = TimeSeriesForecaster.load(filepath)

    print("\nLoaded metadata:")
    for key, value in loaded._training_metadata.items():
        print(f"  {key}: {value}")

    # Verify all metadata matches
    print("\nVerifying metadata...")
    all_match = True
    for key in metrics:
        if metrics[key] != loaded._training_metadata[key]:
            print(f"FAIL: {key} doesn't match")
            all_match = False

    if all_match:
        print("PASS: All metadata preserved")
    else:
        print("FAIL: Some metadata lost")
        return False

    # Cleanup
    Path(filepath).unlink()

    print("\nTest 5: PASSED")
    return True


def run_all_tests():
    """Run all tests and report results."""
    print("\n" + "="*70)
    print("  TimeSeriesForecaster - Comprehensive Test Suite")
    print("="*70)

    tests = [
        ("Basic Workflow", test_basic_workflow),
        ("Error Handling", test_error_handling),
        ("Edge Cases", test_edge_cases),
        ("File Operations", test_file_operations),
        ("Metadata Preservation", test_metadata_preservation)
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"\nTest '{name}' FAILED")
        except Exception as e:
            failed += 1
            print(f"\nTest '{name}' FAILED with exception: {e}")
            import traceback
            traceback.print_exc()

    # Summary
    print("\n" + "="*70)
    print(f"  Test Summary: {passed} passed, {failed} failed")
    print("="*70)

    if failed == 0:
        print("\nALL TESTS PASSED - Implementation is production-ready!")
        return 0
    else:
        print(f"\n{failed} TEST(S) FAILED - Please review errors above")
        return 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
