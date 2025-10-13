"""
Prophet Time Series Forecaster Wrapper

A production-ready wrapper for Facebook Prophet that provides a clean,
user-friendly API for time series forecasting.

Key Features:
- Simple train/predict interface
- Comprehensive input validation
- Robust error handling
- Model persistence (save/load)
- Automatic seasonality detection

Example:
    >>> from time_series_forecaster import TimeSeriesForecaster
    >>> import pandas as pd
    >>>
    >>> # Prepare data
    >>> data = pd.DataFrame({
    ...     'ds': pd.date_range('2020-01-01', periods=365),
    ...     'y': range(365)
    ... })
    >>>
    >>> # Train and predict
    >>> forecaster = TimeSeriesForecaster()
    >>> metrics = forecaster.train(data)
    >>> future = forecaster.predict(periods=30)
    >>>
    >>> # Persist model
    >>> forecaster.save('model.pkl')
    >>> loaded = TimeSeriesForecaster.load('model.pkl')

Requirements:
    - pandas >= 1.0.0
    - prophet >= 1.0.0

Author: Generated via Specification-Driven Development (Method 2)
Date: 2025-10-12
"""

import pickle
import logging
import warnings
from pathlib import Path
from typing import Dict, Any, Optional, List

import pandas as pd
from prophet import Prophet


# ============================================================================
# Custom Exceptions
# ============================================================================


class TimeSeriesError(Exception):
    """Base exception for time series forecaster errors."""
    pass


class ModelNotTrainedError(TimeSeriesError):
    """Raised when prediction/save attempted before training."""
    pass


class InvalidDataError(TimeSeriesError):
    """Raised when input data is invalid or malformed."""
    pass


class ValidationError(TimeSeriesError):
    """Raised when validation checks fail."""
    pass


# ============================================================================
# Error Message Catalog
# ============================================================================


ERROR_MESSAGES = {
    'data_none': "Training data cannot be None. Please provide a pandas DataFrame with 'ds' and 'y' columns.",
    'not_dataframe': "Data must be a pandas DataFrame, got {type}",
    'data_empty': "Data cannot be empty. Please provide at least 2 rows of data.",
    'missing_ds': "Data must have 'ds' column for dates. Found columns: {columns}",
    'missing_y': "Data must have 'y' column for values. Found columns: {columns}",
    'ds_not_datetime': "Column 'ds' must be datetime type or convertible to datetime. Got {dtype}",
    'y_not_numeric': "Column 'y' must be numeric type. Got {dtype}",
    'insufficient_data': "Need at least 2 non-null observations to train. Found {count}",
    'not_trained': "Model must be trained before {operation}. Call train() first.",
    'invalid_periods': "periods must be a positive integer, got {value}",
    'invalid_freq': "Invalid frequency string: {freq}. Use pandas frequency codes (D, W, M, etc.)",
    'file_not_found': "Model file not found: {filepath}",
    'invalid_filepath': "filepath cannot be empty",
    'save_error': "Failed to save model to {filepath}: {error}",
    'load_error': "Failed to load model from {filepath}: {error}",
    'corrupted_file': "Model file is corrupted or invalid format: {filepath}",
    'duplicate_dates': "Warning: Found {count} duplicate dates in data. This may affect forecast quality."
}


# ============================================================================
# Main Class
# ============================================================================


class TimeSeriesForecaster:
    """
    Time series forecaster using Facebook Prophet.

    This class provides a simplified interface to Prophet for time series
    forecasting with automatic validation, error handling, and state management.

    Attributes:
        _model: Prophet model instance (None before training)
        _is_trained: Whether the model has been trained
        _training_metadata: Information about training data
        _freq: Time series frequency (D, W, M, etc.)

    Example:
        >>> forecaster = TimeSeriesForecaster()
        >>> metrics = forecaster.train(data)
        >>> predictions = forecaster.predict(periods=30)
    """

    def __init__(self):
        """
        Initialize an empty time series forecaster.

        Creates a new forecaster instance with no trained model.
        Call train() to train the model on historical data.

        Example:
            >>> forecaster = TimeSeriesForecaster()
            >>> print(forecaster._is_trained)
            False
        """
        self._model: Optional[Prophet] = None
        self._is_trained: bool = False
        self._training_metadata: Dict[str, Any] = {}
        self._freq: Optional[str] = None

    def train(self, data: pd.DataFrame, **kwargs) -> Dict[str, Any]:
        """
        Train the forecaster on historical time series data.

        This method validates the input data, initializes a Prophet model with
        the provided parameters, and trains it on the historical data. Training
        metadata is captured and returned for inspection.

        Args:
            data: DataFrame with required columns:
                - 'ds': datetime column (date stamps)
                - 'y': numeric column (values to forecast)
            **kwargs: Optional Prophet parameters:
                - yearly_seasonality (bool/int): Yearly seasonal component
                - weekly_seasonality (bool/int): Weekly seasonal component
                - daily_seasonality (bool/int): Daily seasonal component
                - seasonality_mode (str): 'additive' or 'multiplicative'
                - changepoint_prior_scale (float): Flexibility of trend changes
                - interval_width (float): Width of uncertainty intervals (0-1)

        Returns:
            Dictionary with training metrics:
                - n_samples (int): Number of training samples
                - start_date (str): First date in training data (ISO format)
                - end_date (str): Last date in training data (ISO format)
                - frequency (str): Detected frequency (D, W, M, etc.)
                - components (List[str]): Active model components
                - null_count (int): Number of null values in 'y'

        Raises:
            InvalidDataError: If data is None, not a DataFrame, or empty
            ValidationError: If required columns missing or have wrong types
            ValidationError: If insufficient data for training (< 2 rows)

        Example:
            >>> data = pd.DataFrame({
            ...     'ds': pd.date_range('2020-01-01', periods=365),
            ...     'y': range(365)
            ... })
            >>> forecaster = TimeSeriesForecaster()
            >>> metrics = forecaster.train(data)
            >>> print(metrics['n_samples'])
            365

        Note:
            Prophet's verbose output is suppressed by default. Missing values
            (NaN) in the 'y' column are handled automatically by Prophet.
        """
        # Validate input data
        self._validate_training_data(data)

        # Create a clean copy with only required columns
        training_data = data[['ds', 'y']].copy()

        # Convert ds to datetime if needed
        if not pd.api.types.is_datetime64_any_dtype(training_data['ds']):
            try:
                training_data['ds'] = pd.to_datetime(training_data['ds'])
            except Exception as e:
                raise ValidationError(
                    ERROR_MESSAGES['ds_not_datetime'].format(dtype=training_data['ds'].dtype)
                ) from e

        # Detect frequency
        self._freq = self._detect_frequency(training_data['ds'])

        # Count null values
        null_count = training_data['y'].isna().sum()

        # Check for duplicate dates (warn but continue)
        duplicate_count = training_data['ds'].duplicated().sum()
        if duplicate_count > 0:
            warnings.warn(
                ERROR_MESSAGES['duplicate_dates'].format(count=duplicate_count),
                UserWarning
            )

        # Suppress Prophet logging
        self._suppress_prophet_logging()

        # Initialize Prophet model with kwargs
        try:
            self._model = Prophet(**kwargs)
        except Exception as e:
            raise ValidationError(f"Failed to initialize Prophet model: {e}") from e

        # Train the model
        try:
            self._model.fit(training_data)
        except Exception as e:
            raise ValidationError(f"Failed to train Prophet model: {e}") from e

        # Mark as trained
        self._is_trained = True

        # Extract metadata
        self._training_metadata = {
            'n_samples': len(training_data),
            'start_date': training_data['ds'].min().isoformat(),
            'end_date': training_data['ds'].max().isoformat(),
            'frequency': self._freq,
            'components': self._get_model_components(),
            'null_count': int(null_count)
        }

        return self._training_metadata

    def predict(self, periods: int = 30, freq: str = 'D') -> pd.DataFrame:
        """
        Generate forecasts for future time periods.

        Creates a future dataframe and generates predictions with uncertainty
        intervals. Returns only the future predictions (not historical fitted values).

        Args:
            periods: Number of future periods to forecast (default: 30)
            freq: Pandas frequency string (default: 'D' for daily)
                Common values: 'D' (daily), 'W' (weekly), 'M' (monthly),
                'H' (hourly), 'T' (minutely)

        Returns:
            DataFrame with columns:
                - ds (datetime): Forecast dates
                - yhat (float): Predicted values
                - yhat_lower (float): Lower bound of prediction interval
                - yhat_upper (float): Upper bound of prediction interval

        Raises:
            ModelNotTrainedError: If model has not been trained yet
            ValidationError: If periods < 1 or freq is invalid

        Example:
            >>> forecaster = TimeSeriesForecaster()
            >>> forecaster.train(data)
            >>> future = forecaster.predict(periods=30, freq='D')
            >>> print(future.head())
                   ds       yhat  yhat_lower  yhat_upper
            0 2021-01-01  100.5       95.2       105.8
            1 2021-01-02  101.2       96.0       106.4

        Note:
            The frequency parameter should match the training data frequency
            for best results. A warning is issued if they don't match.
        """
        # Check if model is trained
        self._check_is_trained('predict')

        # Validate prediction parameters
        self._validate_prediction_params(periods, freq)

        # Warn if frequency doesn't match training data
        if self._freq and freq != self._freq:
            warnings.warn(
                f"Prediction frequency '{freq}' differs from training frequency '{self._freq}'. "
                "This may lead to unexpected results.",
                UserWarning
            )

        # Create future dataframe
        try:
            future = self._model.make_future_dataframe(
                periods=periods,
                freq=freq,
                include_history=True
            )
        except Exception as e:
            raise ValidationError(
                ERROR_MESSAGES['invalid_freq'].format(freq=freq)
            ) from e

        # Generate predictions
        try:
            forecast = self._model.predict(future)
        except Exception as e:
            raise ValidationError(f"Failed to generate predictions: {e}") from e

        # Get the number of historical data points
        n_history = len(self._model.history)

        # Extract only future predictions (exclude history)
        future_forecast = forecast.iloc[n_history:].copy()

        # Return only relevant columns
        result = future_forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].reset_index(drop=True)

        return result

    def save(self, filepath: str) -> None:
        """
        Save trained model to disk.

        Serializes the trained model and metadata to a pickle file. The parent
        directory is created if it doesn't exist. Uses atomic writing (temp file
        + rename) to prevent corruption.

        Args:
            filepath: Path to save the model (e.g., 'model.pkl')

        Raises:
            ModelNotTrainedError: If model has not been trained yet
            ValidationError: If filepath is invalid
            OSError: If file cannot be written (permissions, disk space, etc.)

        Example:
            >>> forecaster = TimeSeriesForecaster()
            >>> forecaster.train(data)
            >>> forecaster.save('my_model.pkl')
            >>> # Model saved successfully

        Note:
            The saved file contains the Prophet model, training metadata,
            and version information for future compatibility.
        """
        # Check if model is trained
        self._check_is_trained('save')

        # Validate filepath
        self._validate_filepath(filepath)

        # Create parent directory if needed
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Prepare data to save
        save_data = {
            'model': self._model,
            'metadata': self._training_metadata,
            'freq': self._freq,
            'version': '1.0'
        }

        # Save atomically (temp file + rename)
        temp_path = path.with_suffix('.tmp')
        try:
            with open(temp_path, 'wb') as f:
                pickle.dump(save_data, f, protocol=pickle.HIGHEST_PROTOCOL)
            temp_path.rename(path)
        except Exception as e:
            # Clean up temp file if it exists
            if temp_path.exists():
                temp_path.unlink()
            raise OSError(
                ERROR_MESSAGES['save_error'].format(filepath=filepath, error=str(e))
            ) from e

    @classmethod
    def load(cls, filepath: str) -> 'TimeSeriesForecaster':
        """
        Load trained model from disk.

        Deserializes a previously saved model and returns a new forecaster
        instance with the loaded model and metadata.

        Args:
            filepath: Path to saved model file (e.g., 'model.pkl')

        Returns:
            TimeSeriesForecaster instance with loaded model

        Raises:
            FileNotFoundError: If file doesn't exist
            ValidationError: If filepath is invalid
            OSError: If file cannot be read
            ValidationError: If file is corrupted or invalid format

        Example:
            >>> loaded = TimeSeriesForecaster.load('my_model.pkl')
            >>> future = loaded.predict(periods=30)
            >>> print(future.head())

        Note:
            The loaded model retains all training metadata and can be used
            immediately for predictions without retraining.
        """
        # Validate filepath
        cls._validate_filepath_static(filepath)

        # Check file exists
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(
                ERROR_MESSAGES['file_not_found'].format(filepath=filepath)
            )

        # Load data from file
        try:
            with open(path, 'rb') as f:
                save_data = pickle.load(f)
        except Exception as e:
            raise OSError(
                ERROR_MESSAGES['load_error'].format(filepath=filepath, error=str(e))
            ) from e

        # Validate loaded data structure
        required_keys = ['model', 'metadata', 'freq', 'version']
        if not all(key in save_data for key in required_keys):
            raise ValidationError(
                ERROR_MESSAGES['corrupted_file'].format(filepath=filepath)
            )

        # Create new instance and restore state
        instance = cls()
        instance._model = save_data['model']
        instance._training_metadata = save_data['metadata']
        instance._freq = save_data['freq']
        instance._is_trained = True

        return instance

    # ========================================================================
    # Validation Helper Methods
    # ========================================================================

    def _validate_training_data(self, data: pd.DataFrame) -> None:
        """
        Validate training data meets all requirements.

        Checks:
        - Data is not None
        - Data is a pandas DataFrame
        - Data is not empty
        - Required columns ('ds', 'y') exist
        - 'ds' is datetime-like
        - 'y' is numeric
        - Sufficient non-null data (>= 2 rows)

        Args:
            data: Training data to validate

        Raises:
            InvalidDataError: If data is None, not DataFrame, or empty
            ValidationError: If data fails validation checks
        """
        # Check not None
        if data is None:
            raise InvalidDataError(ERROR_MESSAGES['data_none'])

        # Check is DataFrame
        if not isinstance(data, pd.DataFrame):
            raise InvalidDataError(
                ERROR_MESSAGES['not_dataframe'].format(type=type(data).__name__)
            )

        # Check not empty
        if len(data) == 0:
            raise InvalidDataError(ERROR_MESSAGES['data_empty'])

        # Check for required columns
        if 'ds' not in data.columns:
            raise ValidationError(
                ERROR_MESSAGES['missing_ds'].format(columns=list(data.columns))
            )
        if 'y' not in data.columns:
            raise ValidationError(
                ERROR_MESSAGES['missing_y'].format(columns=list(data.columns))
            )

        # Check 'ds' is datetime-like (or convertible)
        if not pd.api.types.is_datetime64_any_dtype(data['ds']):
            # Try to convert to datetime to check if it's possible
            try:
                pd.to_datetime(data['ds'])
            except Exception:
                raise ValidationError(
                    ERROR_MESSAGES['ds_not_datetime'].format(dtype=data['ds'].dtype)
                )

        # Check 'y' is numeric
        if not pd.api.types.is_numeric_dtype(data['y']):
            raise ValidationError(
                ERROR_MESSAGES['y_not_numeric'].format(dtype=data['y'].dtype)
            )

        # Check sufficient non-null data
        non_null_count = data['y'].notna().sum()
        if non_null_count < 2:
            raise ValidationError(
                ERROR_MESSAGES['insufficient_data'].format(count=non_null_count)
            )

    def _validate_prediction_params(self, periods: int, freq: str) -> None:
        """
        Validate prediction parameters.

        Args:
            periods: Number of periods to forecast
            freq: Frequency string

        Raises:
            ValidationError: If parameters are invalid
        """
        # Check periods is positive integer
        if not isinstance(periods, int) or periods < 1:
            raise ValidationError(
                ERROR_MESSAGES['invalid_periods'].format(value=periods)
            )

        # Check freq is a string (actual validity checked by Prophet)
        if not isinstance(freq, str) or not freq:
            raise ValidationError(
                ERROR_MESSAGES['invalid_freq'].format(freq=freq)
            )

    def _validate_filepath(self, filepath: str) -> None:
        """
        Validate filepath for saving.

        Args:
            filepath: Path to validate

        Raises:
            ValidationError: If filepath is invalid
        """
        if not filepath or not isinstance(filepath, str):
            raise ValidationError(ERROR_MESSAGES['invalid_filepath'])

    @staticmethod
    def _validate_filepath_static(filepath: str) -> None:
        """
        Static version of filepath validation for classmethod.

        Args:
            filepath: Path to validate

        Raises:
            ValidationError: If filepath is invalid
        """
        if not filepath or not isinstance(filepath, str):
            raise ValidationError(ERROR_MESSAGES['invalid_filepath'])

    def _check_is_trained(self, operation: str) -> None:
        """
        Check if model has been trained.

        Args:
            operation: Name of operation being attempted

        Raises:
            ModelNotTrainedError: If model not trained
        """
        if not self._is_trained:
            raise ModelNotTrainedError(
                ERROR_MESSAGES['not_trained'].format(operation=operation)
            )

    # ========================================================================
    # Helper Methods
    # ========================================================================

    def _detect_frequency(self, dates: pd.Series) -> str:
        """
        Detect the frequency of the time series.

        Infers the most common time delta between consecutive dates.

        Args:
            dates: Series of datetime values

        Returns:
            Frequency string (e.g., 'D', 'W', 'H')
        """
        # Sort dates to ensure correct order
        sorted_dates = dates.sort_values()

        # Try to infer frequency
        try:
            freq = pd.infer_freq(sorted_dates)
            if freq:
                return freq
        except Exception:
            pass

        # Fallback: calculate most common delta
        if len(sorted_dates) > 1:
            deltas = sorted_dates.diff().dropna()
            if len(deltas) > 0:
                median_delta = deltas.median()

                # Map common deltas to frequency codes
                if median_delta == pd.Timedelta(days=1):
                    return 'D'
                elif median_delta == pd.Timedelta(weeks=1):
                    return 'W'
                elif median_delta == pd.Timedelta(hours=1):
                    return 'H'
                elif median_delta >= pd.Timedelta(days=28) and median_delta <= pd.Timedelta(days=31):
                    return 'M'

        # Default to daily if can't determine
        return 'D'

    def _suppress_prophet_logging(self) -> None:
        """
        Suppress verbose output from Prophet and cmdstanpy.

        Prophet can be very verbose during training, which clutters output.
        This suppresses informational messages while keeping warnings/errors.
        """
        # Suppress cmdstanpy logging
        logging.getLogger('cmdstanpy').setLevel(logging.WARNING)

        # Suppress Prophet logging
        logging.getLogger('prophet').setLevel(logging.WARNING)

        # Suppress matplotlib font cache warnings
        logging.getLogger('matplotlib').setLevel(logging.WARNING)

    def _get_model_components(self) -> List[str]:
        """
        Get list of active model components.

        Returns:
            List of component names (e.g., ['trend', 'yearly', 'weekly'])
        """
        components = ['trend']

        if self._model is None:
            return components

        # Check for seasonalities
        if hasattr(self._model, 'yearly_seasonality') and self._model.yearly_seasonality:
            if self._model.yearly_seasonality != 'auto' or 'yearly' in self._model.seasonalities:
                components.append('yearly')

        if hasattr(self._model, 'weekly_seasonality') and self._model.weekly_seasonality:
            if self._model.weekly_seasonality != 'auto' or 'weekly' in self._model.seasonalities:
                components.append('weekly')

        if hasattr(self._model, 'daily_seasonality') and self._model.daily_seasonality:
            if self._model.daily_seasonality != 'auto' or 'daily' in self._model.seasonalities:
                components.append('daily')

        # Add any custom seasonalities
        if hasattr(self._model, 'seasonalities'):
            for season_name in self._model.seasonalities:
                if season_name not in ['yearly', 'weekly', 'daily']:
                    components.append(season_name)

        return components


# ============================================================================
# Module-level convenience function
# ============================================================================


def create_forecaster() -> TimeSeriesForecaster:
    """
    Convenience function to create a new forecaster instance.

    Returns:
        New TimeSeriesForecaster instance

    Example:
        >>> from time_series_forecaster import create_forecaster
        >>> forecaster = create_forecaster()
    """
    return TimeSeriesForecaster()
