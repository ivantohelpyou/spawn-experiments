"""
Comprehensive test suite for TimeSeriesForecaster (Prophet wrapper).
Following Test-Driven Development (TDD) - Method 3.
"""

import unittest
import pandas as pd
import numpy as np
import tempfile
import os
from datetime import datetime, timedelta

from time_series_forecaster import TimeSeriesForecaster


class TestInitialization(unittest.TestCase):
    """Test TimeSeriesForecaster initialization."""

    def test_initialization_creates_instance(self):
        """Test that TimeSeriesForecaster can be instantiated."""
        forecaster = TimeSeriesForecaster()
        self.assertIsInstance(forecaster, TimeSeriesForecaster)

    def test_new_instance_is_not_trained(self):
        """Test that new instance starts in untrained state."""
        forecaster = TimeSeriesForecaster()
        self.assertFalse(forecaster.is_trained())


class TestTraining(unittest.TestCase):
    """Test training functionality."""

    def setUp(self):
        """Set up test data."""
        np.random.seed(42)
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        values = 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5
        self.valid_data = pd.DataFrame({
            'ds': dates,
            'y': values
        })

    def test_train_with_valid_data(self):
        """Test training with valid data returns metrics."""
        forecaster = TimeSeriesForecaster()
        metrics = forecaster.train(self.valid_data)

        self.assertIsInstance(metrics, dict)
        self.assertIn('n_samples', metrics)
        self.assertIn('start_date', metrics)
        self.assertIn('end_date', metrics)
        self.assertIn('components', metrics)
        self.assertEqual(metrics['n_samples'], 100)

    def test_train_sets_trained_flag(self):
        """Test that training sets the is_trained flag."""
        forecaster = TimeSeriesForecaster()
        forecaster.train(self.valid_data)
        self.assertTrue(forecaster.is_trained())

    def test_train_with_none_data_raises_error(self):
        """Test that training with None raises ValueError."""
        forecaster = TimeSeriesForecaster()
        with self.assertRaises(ValueError) as context:
            forecaster.train(None)
        self.assertIn('data', str(context.exception).lower())

    def test_train_with_empty_dataframe_raises_error(self):
        """Test that training with empty DataFrame raises ValueError."""
        forecaster = TimeSeriesForecaster()
        empty_df = pd.DataFrame()
        with self.assertRaises(ValueError) as context:
            forecaster.train(empty_df)
        self.assertIn('empty', str(context.exception).lower())

    def test_train_with_missing_ds_column_raises_error(self):
        """Test that missing 'ds' column raises ValueError."""
        forecaster = TimeSeriesForecaster()
        bad_data = pd.DataFrame({'y': [1, 2, 3]})
        with self.assertRaises(ValueError) as context:
            forecaster.train(bad_data)
        self.assertIn('ds', str(context.exception).lower())

    def test_train_with_missing_y_column_raises_error(self):
        """Test that missing 'y' column raises ValueError."""
        forecaster = TimeSeriesForecaster()
        bad_data = pd.DataFrame({'ds': pd.date_range('2020-01-01', periods=3)})
        with self.assertRaises(ValueError) as context:
            forecaster.train(bad_data)
        self.assertIn('y', str(context.exception).lower())

    def test_train_with_non_datetime_ds_raises_error(self):
        """Test that non-datetime 'ds' column raises ValueError."""
        forecaster = TimeSeriesForecaster()
        bad_data = pd.DataFrame({
            'ds': ['2020-01-01', '2020-01-02', '2020-01-03'],
            'y': [1, 2, 3]
        })
        with self.assertRaises(ValueError) as context:
            forecaster.train(bad_data)
        self.assertIn('datetime', str(context.exception).lower())

    def test_train_with_non_numeric_y_raises_error(self):
        """Test that non-numeric 'y' column raises ValueError."""
        forecaster = TimeSeriesForecaster()
        bad_data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=3),
            'y': ['a', 'b', 'c']
        })
        with self.assertRaises(ValueError) as context:
            forecaster.train(bad_data)
        self.assertIn('numeric', str(context.exception).lower())

    def test_train_with_insufficient_data_raises_error(self):
        """Test that single data point raises ValueError."""
        forecaster = TimeSeriesForecaster()
        bad_data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=1),
            'y': [100]
        })
        with self.assertRaises(ValueError) as context:
            forecaster.train(bad_data)
        self.assertIn('2', str(context.exception).lower())

    def test_train_with_nan_values_in_y(self):
        """Test that NaN values in 'y' column are handled."""
        forecaster = TimeSeriesForecaster()
        data_with_nan = self.valid_data.copy()
        data_with_nan.loc[5, 'y'] = np.nan

        # Should either work or raise clear error
        try:
            metrics = forecaster.train(data_with_nan)
            self.assertIsInstance(metrics, dict)
        except ValueError as e:
            self.assertIn('nan', str(e).lower())

    def test_train_with_kwargs_passes_to_prophet(self):
        """Test that kwargs are passed to Prophet."""
        forecaster = TimeSeriesForecaster()
        metrics = forecaster.train(
            self.valid_data,
            yearly_seasonality=False,
            weekly_seasonality=True,
            daily_seasonality=False
        )
        self.assertIsInstance(metrics, dict)

    def test_train_returns_correct_date_range(self):
        """Test that training returns correct start and end dates."""
        forecaster = TimeSeriesForecaster()
        metrics = forecaster.train(self.valid_data)

        expected_start = self.valid_data['ds'].min().strftime('%Y-%m-%d')
        expected_end = self.valid_data['ds'].max().strftime('%Y-%m-%d')

        self.assertEqual(metrics['start_date'], expected_start)
        self.assertEqual(metrics['end_date'], expected_end)


class TestPrediction(unittest.TestCase):
    """Test prediction functionality."""

    def setUp(self):
        """Set up trained forecaster."""
        np.random.seed(42)
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        values = 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5
        self.valid_data = pd.DataFrame({
            'ds': dates,
            'y': values
        })
        self.forecaster = TimeSeriesForecaster()
        self.forecaster.train(self.valid_data)

    def test_predict_without_training_raises_error(self):
        """Test that predicting before training raises RuntimeError."""
        untrained = TimeSeriesForecaster()
        with self.assertRaises(RuntimeError) as context:
            untrained.predict()
        self.assertIn('trained', str(context.exception).lower())

    def test_predict_returns_dataframe(self):
        """Test that predict returns a DataFrame."""
        result = self.forecaster.predict(periods=10)
        self.assertIsInstance(result, pd.DataFrame)

    def test_predict_has_required_columns(self):
        """Test that prediction has required columns."""
        result = self.forecaster.predict(periods=10)
        required_columns = ['ds', 'yhat', 'yhat_lower', 'yhat_upper']
        for col in required_columns:
            self.assertIn(col, result.columns)

    def test_predict_returns_correct_number_of_periods(self):
        """Test that prediction returns requested number of periods."""
        periods = 30
        result = self.forecaster.predict(periods=periods)
        self.assertEqual(len(result), periods)

    def test_predict_with_negative_periods_raises_error(self):
        """Test that negative periods raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.forecaster.predict(periods=-1)
        self.assertIn('period', str(context.exception).lower())

    def test_predict_with_zero_periods_raises_error(self):
        """Test that zero periods raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.forecaster.predict(periods=0)
        self.assertIn('period', str(context.exception).lower())

    def test_predict_with_different_frequencies(self):
        """Test predictions with different frequencies."""
        for freq in ['D', 'W', 'M']:
            result = self.forecaster.predict(periods=5, freq=freq)
            self.assertEqual(len(result), 5)
            self.assertIsInstance(result, pd.DataFrame)

    def test_predict_with_invalid_frequency_raises_error(self):
        """Test that invalid frequency raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.forecaster.predict(periods=10, freq='INVALID')
        self.assertIn('freq', str(context.exception).lower())

    def test_predict_dates_are_in_future(self):
        """Test that predicted dates are after training data."""
        result = self.forecaster.predict(periods=10)
        last_training_date = self.valid_data['ds'].max()
        first_prediction_date = result['ds'].min()
        self.assertGreater(first_prediction_date, last_training_date)

    def test_predict_values_are_numeric(self):
        """Test that predicted values are numeric."""
        result = self.forecaster.predict(periods=10)
        self.assertTrue(pd.api.types.is_numeric_dtype(result['yhat']))
        self.assertTrue(pd.api.types.is_numeric_dtype(result['yhat_lower']))
        self.assertTrue(pd.api.types.is_numeric_dtype(result['yhat_upper']))

    def test_predict_bounds_are_ordered(self):
        """Test that yhat_lower <= yhat <= yhat_upper."""
        result = self.forecaster.predict(periods=10)
        for idx in result.index:
            self.assertLessEqual(result.loc[idx, 'yhat_lower'], result.loc[idx, 'yhat'])
            self.assertLessEqual(result.loc[idx, 'yhat'], result.loc[idx, 'yhat_upper'])


class TestSaveLoad(unittest.TestCase):
    """Test save and load functionality."""

    def setUp(self):
        """Set up trained forecaster and temp directory."""
        np.random.seed(42)
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        values = 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5
        self.valid_data = pd.DataFrame({
            'ds': dates,
            'y': values
        })
        self.forecaster = TimeSeriesForecaster()
        self.forecaster.train(self.valid_data)
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temp directory."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_save_without_training_raises_error(self):
        """Test that saving untrained model raises RuntimeError."""
        untrained = TimeSeriesForecaster()
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        with self.assertRaises(RuntimeError) as context:
            untrained.save(filepath)
        self.assertIn('trained', str(context.exception).lower())

    def test_save_creates_file(self):
        """Test that save creates a file."""
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        self.forecaster.save(filepath)
        self.assertTrue(os.path.exists(filepath))

    def test_save_to_invalid_path_raises_error(self):
        """Test that saving to invalid path raises OSError."""
        invalid_path = '/nonexistent/directory/model.pkl'
        with self.assertRaises(OSError):
            self.forecaster.save(invalid_path)

    def test_load_nonexistent_file_raises_error(self):
        """Test that loading nonexistent file raises FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            TimeSeriesForecaster.load('/nonexistent/file.pkl')

    def test_load_returns_forecaster_instance(self):
        """Test that load returns a TimeSeriesForecaster instance."""
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        self.forecaster.save(filepath)
        loaded = TimeSeriesForecaster.load(filepath)
        self.assertIsInstance(loaded, TimeSeriesForecaster)

    def test_loaded_model_is_trained(self):
        """Test that loaded model is in trained state."""
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        self.forecaster.save(filepath)
        loaded = TimeSeriesForecaster.load(filepath)
        self.assertTrue(loaded.is_trained())

    def test_loaded_model_can_predict(self):
        """Test that loaded model can make predictions."""
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        self.forecaster.save(filepath)
        loaded = TimeSeriesForecaster.load(filepath)
        result = loaded.predict(periods=10)
        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 10)

    def test_loaded_model_predictions_match_original(self):
        """Test that loaded model produces same predictions as original."""
        # Make prediction with original
        original_pred = self.forecaster.predict(periods=10)

        # Save and load
        filepath = os.path.join(self.temp_dir, 'model.pkl')
        self.forecaster.save(filepath)
        loaded = TimeSeriesForecaster.load(filepath)

        # Make prediction with loaded model
        loaded_pred = loaded.predict(periods=10)

        # Compare predictions (dates should be identical, values very close)
        # Prophet has some MCMC randomness in uncertainty intervals
        pd.testing.assert_frame_equal(
            original_pred[['ds']],
            loaded_pred[['ds']]
        )

        # Check that predictions are very close (within 5%)
        for col in ['yhat', 'yhat_lower', 'yhat_upper']:
            np.testing.assert_allclose(
                original_pred[col].values,
                loaded_pred[col].values,
                rtol=0.05,
                atol=1.0
            )

    def test_load_corrupted_file_raises_error(self):
        """Test that loading corrupted file raises OSError."""
        filepath = os.path.join(self.temp_dir, 'corrupted.pkl')
        with open(filepath, 'w') as f:
            f.write('This is not a valid pickle file')

        with self.assertRaises(OSError):
            TimeSeriesForecaster.load(filepath)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def test_train_with_single_valid_row_after_nan_removal(self):
        """Test training when NaN removal leaves insufficient data."""
        forecaster = TimeSeriesForecaster()
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=3),
            'y': [100, np.nan, np.nan]
        })
        # Should raise error about insufficient data
        with self.assertRaises(ValueError):
            forecaster.train(data)

    def test_train_with_all_same_values(self):
        """Test training with constant values (no variation)."""
        forecaster = TimeSeriesForecaster()
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=100, freq='D'),
            'y': [100] * 100
        })
        # Should work, Prophet can handle this
        metrics = forecaster.train(data)
        self.assertIsInstance(metrics, dict)

    def test_train_with_very_small_dataset(self):
        """Test training with minimum viable dataset (2 points)."""
        forecaster = TimeSeriesForecaster()
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=2),
            'y': [100, 101]
        })
        metrics = forecaster.train(data)
        self.assertEqual(metrics['n_samples'], 2)

    def test_predict_with_large_periods(self):
        """Test prediction with large number of periods."""
        np.random.seed(42)
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=100, freq='D'),
            'y': 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5
        })
        forecaster = TimeSeriesForecaster()
        forecaster.train(data)

        result = forecaster.predict(periods=365)  # 1 year ahead
        self.assertEqual(len(result), 365)

    def test_retrain_on_same_forecaster(self):
        """Test that retraining updates the model."""
        forecaster = TimeSeriesForecaster()

        # First training
        data1 = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=50, freq='D'),
            'y': 100 + np.arange(50) * 0.5
        })
        metrics1 = forecaster.train(data1)
        self.assertEqual(metrics1['n_samples'], 50)

        # Second training (retrain)
        data2 = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=100, freq='D'),
            'y': 100 + np.arange(100) * 0.5
        })
        metrics2 = forecaster.train(data2)
        self.assertEqual(metrics2['n_samples'], 100)

    def test_train_with_duplicate_dates(self):
        """Test training with duplicate dates."""
        forecaster = TimeSeriesForecaster()
        dates = pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-02', '2020-01-03'])
        data = pd.DataFrame({
            'ds': dates,
            'y': [100, 101, 102, 103]
        })
        # Should either handle gracefully or raise clear error
        try:
            metrics = forecaster.train(data)
            self.assertIsInstance(metrics, dict)
        except ValueError as e:
            self.assertIn('duplicate', str(e).lower())

    def test_dataframe_with_extra_columns(self):
        """Test that DataFrame with extra columns still works."""
        forecaster = TimeSeriesForecaster()
        data = pd.DataFrame({
            'ds': pd.date_range('2020-01-01', periods=100, freq='D'),
            'y': 100 + np.arange(100) * 0.5 + np.random.randn(100) * 5,
            'extra_column': range(100),
            'another_column': ['a'] * 100
        })
        metrics = forecaster.train(data)
        self.assertIsInstance(metrics, dict)


if __name__ == '__main__':
    unittest.main()
