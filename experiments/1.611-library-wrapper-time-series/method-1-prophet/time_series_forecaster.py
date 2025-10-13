"""
Prophet Time Series Forecaster Wrapper

A simple wrapper around Facebook Prophet for time series forecasting.

Example usage:
    forecaster = TimeSeriesForecaster()

    # Train
    data = pd.DataFrame({
        'ds': pd.date_range('2020-01-01', periods=365, freq='D'),
        'y': [100 + i + np.random.randn()*10 for i in range(365)]
    })
    metrics = forecaster.train(data)

    # Predict
    future = forecaster.predict(periods=30)
    print(future[['ds', 'yhat', 'yhat_lower', 'yhat_upper']])

    # Save/Load
    forecaster.save('model.pkl')
    loaded = TimeSeriesForecaster.load('model.pkl')
"""

import pickle
import pandas as pd
from prophet import Prophet


class TimeSeriesForecaster:
    """
    Wrapper for Prophet time series forecasting.

    Provides a simplified interface for training, prediction, and model persistence.
    """

    def __init__(self):
        """Initialize empty forecaster."""
        self.model = None
        self._is_trained = False
        self._freq = None

    def train(self, data, **kwargs):
        """
        Train the forecaster on historical time series data.

        Args:
            data (pd.DataFrame): Historical data with columns 'ds' (date) and 'y' (value)
            **kwargs: Optional Prophet parameters (yearly_seasonality, weekly_seasonality, etc.)

        Returns:
            dict: Training metrics

        Raises:
            ValueError: If data is invalid
        """
        # Basic validation
        if data is None or len(data) == 0:
            raise ValueError("data cannot be None or empty")

        if 'ds' not in data.columns or 'y' not in data.columns:
            raise ValueError("data must have 'ds' and 'y' columns")

        if len(data) < 2:
            raise ValueError("data must have at least 2 rows for training")

        # Create and train Prophet model
        self.model = Prophet(**kwargs)
        self.model.fit(data)
        self._is_trained = True

        # Infer frequency from data
        if len(data) > 1:
            time_diff = data['ds'].iloc[1] - data['ds'].iloc[0]
            if time_diff.days >= 1:
                self._freq = 'D'
            else:
                self._freq = 'H'

        # Return training metrics
        return {
            'n_samples': len(data),
            'start_date': str(data['ds'].min()),
            'end_date': str(data['ds'].max()),
            'components': ['trend', 'seasonality']
        }

    def predict(self, periods=30, freq='D'):
        """
        Generate forecasts for future time periods.

        Args:
            periods (int): Number of future periods to forecast
            freq (str): Frequency ('D' for daily, 'W' for weekly, etc.)

        Returns:
            pd.DataFrame: Forecast with columns [ds, yhat, yhat_lower, yhat_upper]

        Raises:
            RuntimeError: If model not trained
            ValueError: If periods < 1
        """
        if not self._is_trained:
            raise RuntimeError("Model must be trained before predicting. Call train() first.")

        if periods < 1:
            raise ValueError("periods must be >= 1")

        # Create future dataframe
        future = self.model.make_future_dataframe(periods=periods, freq=freq)

        # Generate predictions
        forecast = self.model.predict(future)

        # Return only future predictions (not historical)
        forecast_future = forecast.tail(periods)

        return forecast_future[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

    def save(self, filepath):
        """
        Save trained model to disk.

        Args:
            filepath (str): Path to save the model

        Raises:
            RuntimeError: If model not trained
        """
        if not self._is_trained:
            raise RuntimeError("Cannot save untrained model. Call train() first.")

        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                '_is_trained': self._is_trained,
                '_freq': self._freq
            }, f)

    @classmethod
    def load(cls, filepath):
        """
        Load trained model from disk.

        Args:
            filepath (str): Path to saved model

        Returns:
            TimeSeriesForecaster: Loaded forecaster instance

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        with open(filepath, 'rb') as f:
            data = pickle.load(f)

        forecaster = cls()
        forecaster.model = data['model']
        forecaster._is_trained = data['_is_trained']
        forecaster._freq = data.get('_freq', 'D')

        return forecaster
