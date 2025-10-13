"""
Prophet Time Series Forecaster Wrapper.

A clean, user-friendly wrapper for Facebook Prophet time series forecasting.
Provides simplified API with robust error handling and validation.
"""

import pandas as pd
import pickle
from pathlib import Path
from typing import Optional, Dict, List
from prophet import Prophet
import logging

# Suppress Prophet's verbose output
logging.getLogger('prophet').setLevel(logging.WARNING)
logging.getLogger('cmdstanpy').setLevel(logging.WARNING)


class TimeSeriesForecaster:
    """
    Simplified wrapper for Prophet time series forecasting.

    Provides a clean API for training, prediction, and model persistence
    with comprehensive input validation and error handling.

    Example:
        >>> import pandas as pd
        >>> data = pd.DataFrame({
        ...     'ds': pd.date_range('2020-01-01', periods=365),
        ...     'y': range(365)
        ... })
        >>> forecaster = TimeSeriesForecaster()
        >>> metrics = forecaster.train(data)
        >>> predictions = forecaster.predict(periods=30)
    """

    def __init__(self):
        """Initialize an empty time series forecaster."""
        self._model: Optional[Prophet] = None
        self._is_trained: bool = False
        self._training_metadata: Optional[Dict] = None

    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """
        Train the forecaster on historical time series data.

        Args:
            data: DataFrame with required columns:
                - 'ds': datetime column (date stamps)
                - 'y': numeric column (values to forecast)
            **kwargs: Optional Prophet parameters:
                - yearly_seasonality: bool/int
                - weekly_seasonality: bool/int
                - daily_seasonality: bool/int
                - seasonality_mode: 'additive' or 'multiplicative'
                - changepoint_prior_scale: float

        Returns:
            Dictionary with training metrics:
                - n_samples: Number of training samples
                - start_date: First date in training data
                - end_date: Last date in training data
                - components: List of model components

        Raises:
            ValueError: If data is invalid, missing columns, or has wrong types
        """
        # Validate input is DataFrame
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Data must be a pandas DataFrame")

        # Check for required columns
        if 'ds' not in data.columns:
            raise ValueError("DataFrame must contain 'ds' column (datetime)")

        if 'y' not in data.columns:
            raise ValueError("DataFrame must contain 'y' column (numeric values)")

        # Validate data has sufficient rows
        if len(data) == 0:
            raise ValueError("Data is empty. At least 2 rows required for training")

        if len(data) < 2:
            raise ValueError("Insufficient data. At least 2 rows required for training")

        # Validate 'ds' column is datetime
        if not pd.api.types.is_datetime64_any_dtype(data['ds']):
            raise ValueError("Column 'ds' must be datetime type")

        # Validate 'y' column is numeric
        if not pd.api.types.is_numeric_dtype(data['y']):
            raise ValueError("Column 'y' must be numeric type")

        # Create and configure Prophet model
        self._model = Prophet(**kwargs)

        # Train the model
        self._model.fit(data)
        self._is_trained = True

        # Collect training metadata
        self._training_metadata = {
            'n_samples': len(data),
            'start_date': str(data['ds'].min()),
            'end_date': str(data['ds'].max()),
            'components': self._get_model_components()
        }

        return self._training_metadata

    def predict(self, periods: int = 30, freq: str = 'D') -> pd.DataFrame:
        """
        Generate forecasts for future time periods.

        Args:
            periods: Number of future periods to forecast (default: 30)
            freq: Frequency of predictions ('D'=daily, 'W'=weekly, 'M'=monthly, etc.)

        Returns:
            DataFrame with columns:
                - ds: Forecast date
                - yhat: Predicted value
                - yhat_lower: Lower bound of prediction interval
                - yhat_upper: Upper bound of prediction interval

        Raises:
            RuntimeError: If model not trained yet
            ValueError: If periods < 1 or freq is invalid
        """
        # Check model is trained
        if not self._is_trained or self._model is None:
            raise RuntimeError("Model not trained. Call train() first")

        # Validate periods
        if periods < 1:
            raise ValueError("Periods must be at least 1")

        # Create future dataframe
        future = self._model.make_future_dataframe(periods=periods, freq=freq)

        # Generate predictions
        forecast = self._model.predict(future)

        # Return only future predictions with required columns
        result = forecast.tail(periods)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].reset_index(drop=True)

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
        if not self._is_trained or self._model is None:
            raise RuntimeError("Model not trained. Call train() first")

        # Save model using pickle
        try:
            with open(filepath, 'wb') as f:
                pickle.dump({
                    'model': self._model,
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
        # Check file exists
        if not Path(filepath).exists():
            raise FileNotFoundError(f"Model file not found: {filepath}")

        # Load model
        try:
            with open(filepath, 'rb') as f:
                saved_data = pickle.load(f)

            # Create new instance
            instance = cls()
            instance._model = saved_data['model']
            instance._training_metadata = saved_data['metadata']
            instance._is_trained = True

            return instance
        except Exception as e:
            raise OSError(f"Failed to load model: {str(e)}")

    def _get_model_components(self) -> List[str]:
        """
        Extract component names from trained Prophet model.

        Returns:
            List of component names (e.g., ['trend', 'yearly', 'weekly'])
        """
        if self._model is None:
            return []

        components = ['trend']

        # Check for seasonality components
        if hasattr(self._model, 'seasonalities') and self._model.seasonalities:
            components.extend(list(self._model.seasonalities.keys()))

        return components
