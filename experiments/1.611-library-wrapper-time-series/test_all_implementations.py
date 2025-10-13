#!/usr/bin/env python3
"""
Functional test script for all 4 Prophet time series forecaster implementations.
Tests basic functionality: train, predict, save/load.
"""

import sys
import os
import tempfile
import pandas as pd
import numpy as np

# Test data
np.random.seed(42)
dates = pd.date_range('2020-01-01', periods=100, freq='D')
trend = np.linspace(100, 150, 100)
weekly = 10 * np.sin(2 * np.pi * np.arange(100) / 7)
noise = np.random.randn(100) * 5

TEST_DATA = pd.DataFrame({
    'ds': dates,
    'y': trend + weekly + noise
})


def test_implementation(impl_dir, impl_name):
    """Test a single implementation."""
    print(f"\n{'='*60}")
    print(f"Testing: {impl_name}")
    print('='*60)

    # Add implementation directory to path
    sys.path.insert(0, impl_dir)

    try:
        # Import the forecaster
        from time_series_forecaster import TimeSeriesForecaster

        # Test 1: Initialize
        print("✓ Import successful")
        forecaster = TimeSeriesForecaster()
        print("✓ Initialization successful")

        # Test 2: Train
        try:
            metrics = forecaster.train(TEST_DATA.copy())
            print(f"✓ Training successful - Metrics: {metrics}")
        except Exception as e:
            print(f"✗ Training failed: {e}")
            return False

        # Test 3: Predict
        try:
            result = forecaster.predict(periods=10, freq='D')
            print(f"✓ Prediction successful - Shape: {result.shape}")

            # Validate output structure
            assert isinstance(result, pd.DataFrame), "Result must be DataFrame"
            assert 'ds' in result.columns, "Missing 'ds' column"
            assert 'yhat' in result.columns, "Missing 'yhat' column"
            assert 'yhat_lower' in result.columns, "Missing 'yhat_lower' column"
            assert 'yhat_upper' in result.columns, "Missing 'yhat_upper' column"
            assert len(result) == 10, f"Expected 10 predictions, got {len(result)}"
            print("✓ Output validation passed")

        except Exception as e:
            print(f"✗ Prediction failed: {e}")
            return False

        # Test 4: Save/Load
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as f:
                temp_path = f.name

            forecaster.save(temp_path)
            print("✓ Save successful")

            loaded = TimeSeriesForecaster.load(temp_path)
            print("✓ Load successful")

            # Verify loaded model works
            loaded_result = loaded.predict(periods=5, freq='D')
            print(f"✓ Loaded model prediction successful - Shape: {loaded_result.shape}")

            # Cleanup
            os.unlink(temp_path)

        except Exception as e:
            print(f"✗ Save/Load failed: {e}")
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.unlink(temp_path)
            return False

        print(f"\n✅ {impl_name}: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ {impl_name}: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Clean up sys.path
        if impl_dir in sys.path:
            sys.path.remove(impl_dir)
        # Remove from modules to allow reimport
        if 'time_series_forecaster' in sys.modules:
            del sys.modules['time_series_forecaster']


def main():
    """Test all implementations."""
    base_dir = os.path.dirname(os.path.abspath(__file__))

    implementations = [
        ('method-1-prophet', 'Method 1: Prophet (Immediate)'),
        ('method-2-prophet', 'Method 2: Prophet (Specification-Driven)'),
        ('method-3-prophet', 'Method 3: Prophet (TDD)'),
        ('method-4-prophet', 'Method 4: Prophet (Adaptive TDD)'),
    ]

    results = {}

    for impl_dir, impl_name in implementations:
        impl_path = os.path.join(base_dir, impl_dir)
        if os.path.exists(impl_path):
            results[impl_name] = test_implementation(impl_path, impl_name)
        else:
            print(f"\n❌ {impl_name}: Directory not found at {impl_path}")
            results[impl_name] = False

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for name, status in results.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {name}")

    print(f"\nPassed: {passed}/{total}")

    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
