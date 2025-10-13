"""
TimeSeriesForecaster: A clean wrapper for Facebook Prophet.

Provides a simplified API for time series forecasting with Prophet,
handling common validation, state management, and error cases.
"""

import pandas as pd
import numpy as np
import pickle
import os
from typing import Optional, Dict, List
from prophet import Prophet


class TimeSeriesForecaster:
    """
    A user-friendly wrapper for Facebook Prophet time series forecasting.

    Example:
        >>> forecaster = TimeSeriesForecaster()
        >>> data = pd.DataFrame({
        ...     'ds': pd.date_range('2020-01-01', periods=365, freq='D'),
        ...     'y': np.random.randn(365) + 100
        ... })
        >>> metrics = forecaster.train(data)
        >>> predictions = forecaster.predict(periods=30)
        >>> forecaster.save('model.pkl')
        >>> loaded = TimeSeriesForecaster.load('model.pkl')
    """

    def __init__(self):
        """Initialize an empty TimeSeriesForecaster."""
        self._model: Optional[Prophet] = None
        self._trained: bool = False
        self._training_metadata: Dict = {}

    def is_trained(self) -> bool:
        """
        Check if the model has been trained.

        Returns:
            bool: True if model is trained, False otherwise.
        """
        return self._trained

    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """
        Train the forecaster on historical time series data.

        Args:
            data: DataFrame with columns:
                - 'ds': datetime column (date stamps)
                - 'y': numeric column (values to forecast)
            **kwargs: Optional Prophet parameters:
                - yearly_seasonality (bool/int): Yearly seasonal component
                - weekly_seasonality (bool/int): Weekly seasonal component
                - daily_seasonality (bool/int): Daily seasonal component
                - seasonality_mode (str): 'additive' or 'multiplicative'
                - changepoint_prior_scale (float): Flexibility of trend changes

        Returns:
            Dictionary with training metrics:
                - n_samples: Number of training samples
                - start_date: First date in training data
                - end_date: Last date in training data
                - components: List of model components

        Raises:
            ValueError: If data is invalid (None, empty, missing columns, wrong types)
            ValueError: If data has insufficient rows (< 2)
        """
        # Validate input is not None
        if data is None:
            raise ValueError("Data cannot be None")

        # Validate input is DataFrame
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Data must be a pandas DataFrame")

        # Validate not empty
        if len(data) == 0:
            raise ValueError("Data cannot be empty")

        # Validate required columns exist
        if 'ds' not in data.columns:
            raise ValueError("Data must contain 'ds' column for dates")

        if 'y' not in data.columns:
            raise ValueError("Data must contain 'y' column for values")

        # Validate 'ds' column is datetime
        if not pd.api.types.is_datetime64_any_dtype(data['ds']):
            raise ValueError("Column 'ds' must be datetime type")

        # Validate 'y' column is numeric
        if not pd.api.types.is_numeric_dtype(data['y']):
            raise ValueError("Column 'y' must be numeric type")

        # Check for NaN values and handle them
        data_clean = data.dropna(subset=['y'])

        # Validate sufficient data (at least 2 points)
        if len(data_clean) < 2:
            raise ValueError("Insufficient data for training (need at least 2 valid samples)")

        # Check for duplicate dates
        if data_clean['ds'].duplicated().any():
            # Prophet can handle duplicates, but we'll warn via validation
            # For now, we'll allow it as Prophet aggregates them
            pass

        # Initialize Prophet model with kwargs
        # Suppress verbose output by default
        import logging
        logging.getLogger('prophet').setLevel(logging.WARNING)
        logging.getLogger('cmdstanpy').setLevel(logging.WARNING)

        self._model = Prophet(**kwargs)

        # Fit the model
        self._model.fit(data_clean)

        # Mark as trained
        self._trained = True

        # Store training metadata
        self._training_metadata = {
            'n_samples': len(data_clean),
            'start_date': data_clean['ds'].min().strftime('%Y-%m-%d'),
            'end_date': data_clean['ds'].max().strftime('%Y-%m-%d'),
        }

        # Extract components from the model
        components = ['trend']
        if self._model.yearly_seasonality:
            components.append('yearly')
        if self._model.weekly_seasonality:
            components.append('weekly')
        if self._model.daily_seasonality:
            components.append('daily')

        self._training_metadata['components'] = components

        return self._training_metadata

    def predict(self, periods: int = 30, freq: str = 'D') -> pd.DataFrame:
        """
        Generate forecasts for future time periods.

        Args:
            periods: Number of future periods to forecast (default: 30)
            freq: Frequency of predictions (default: 'D' for daily)
                  Options: 'D'=daily, 'W'=weekly, 'M'=monthly, etc.

        Returns:
            DataFrame with columns:
                - ds: Forecast date
                - yhat: Predicted value
                - yhat_lower: Lower bound of prediction interval
                - yhat_upper: Upper bound of prediction interval

        Raises:
            RuntimeError: If model not trained yet
            ValueError: If periods < 1
            ValueError: If freq is invalid
        """
        # Check if model is trained
        if not self._trained or self._model is None:
            raise RuntimeError("Model must be trained before making predictions")

        # Validate periods
        if periods < 1:
            raise ValueError("Periods must be at least 1")

        # Validate frequency
        valid_freqs = ['D', 'W', 'M', 'Q', 'Y', 'H', 'T', 'S', 'MS', 'QS', 'YS']
        if freq not in valid_freqs:
            raise ValueError(f"Invalid frequency '{freq}'. Must be one of: {', '.join(valid_freqs)}")

        # Create future dataframe
        try:
            future = self._model.make_future_dataframe(periods=periods, freq=freq)
        except Exception as e:
            raise ValueError(f"Error creating future dataframe with freq='{freq}': {str(e)}")

        # Make predictions
        forecast = self._model.predict(future)

        # Extract only future predictions (not historical)
        # We want only the last 'periods' rows
        future_forecast = forecast.tail(periods)

        # Return only the required columns
        result = future_forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].reset_index(drop=True)

        return result

    def save(self, filepath: str) -> None:
        """
        Save trained model to disk.

        Args:
            filepath: Path to save the model

        Raises:
            RuntimeError: If model not trained yet
            OSError: If file cannot be written
        """
        # Check if model is trained
        if not self._trained or self._model is None:
            raise RuntimeError("Model must be trained before saving")

        # Validate filepath parent directory exists
        parent_dir = os.path.dirname(filepath)
        if parent_dir and not os.path.exists(parent_dir):
            raise OSError(f"Directory does not exist: {parent_dir}")

        # Save the model and metadata
        try:
            with open(filepath, 'wb') as f:
                pickle.dump({
                    'model': self._model,
                    'trained': self._trained,
                    'metadata': self._training_metadata
                }, f)
        except Exception as e:
            raise OSError(f"Failed to save model: {str(e)}")

    @classmethod
    def load(cls, filepath: str) -> 'TimeSeriesForecaster':
        """
        Load trained model from disk.

        Args:
            filepath: Path to saved model

        Returns:
            TimeSeriesForecaster instance with loaded model

        Raises:
            FileNotFoundError: If file doesn't exist
            OSError: If file cannot be read or is corrupted
        """
        # Check if file exists
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        # Load the model
        try:
            with open(filepath, 'rb') as f:
                saved_data = pickle.load(f)

            # Create new instance
            instance = cls()
            instance._model = saved_data['model']
            instance._trained = saved_data['trained']
            instance._training_metadata = saved_data['metadata']

            return instance

        except pickle.UnpicklingError as e:
            raise OSError(f"Failed to load model (file may be corrupted): {str(e)}")
        except Exception as e:
            raise OSError(f"Failed to load model: {str(e)}")
