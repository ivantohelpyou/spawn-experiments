# Task Specification: Prophet Time Series Wrapper

**Experiment**: 1.611
**Target Library**: Prophet (Facebook/Meta time series forecasting)
**Task**: Create a clean, user-friendly wrapper for Prophet

---

## Requirements

### Core Functionality

The wrapper must provide a simplified API for Prophet time series forecasting:

```python
from time_series_forecaster import TimeSeriesForecaster

# Initialize
forecaster = TimeSeriesForecaster()

# Train on historical data
# ds = date column, y = value column
data = pd.DataFrame({
    'ds': pd.date_range('2020-01-01', periods=365, freq='D'),
    'y': [100 + i + np.random.randn()*10 for i in range(365)]
})
metrics = forecaster.train(data)

# Make predictions
future = forecaster.predict(periods=30)  # 30 days ahead
# Returns: pd.DataFrame with columns [ds, yhat, yhat_lower, yhat_upper]

# Save and load
forecaster.save('model.pkl')
loaded = TimeSeriesForecaster.load('model.pkl')
```

---

## API Specification

### `TimeSeriesForecaster()`

Initialize an empty time series forecaster.

**Returns**: TimeSeriesForecaster instance

---

### `train(data, **kwargs) -> dict`

Train the forecaster on historical time series data.

**Parameters**:
- `data` (pd.DataFrame): Historical data with columns:
  - `ds`: datetime column (date stamps)
  - `y`: numeric column (values to forecast)
- `**kwargs`: Optional Prophet parameters:
  - `yearly_seasonality` (bool/int): Yearly seasonal component
  - `weekly_seasonality` (bool/int): Weekly seasonal component
  - `daily_seasonality` (bool/int): Daily seasonal component
  - `seasonality_mode` (str): 'additive' or 'multiplicative'
  - `changepoint_prior_scale` (float): Flexibility of trend changes

**Returns**: Dictionary with training metrics:
```python
{
    'n_samples': int,           # Number of training samples
    'start_date': str,          # First date in training data
    'end_date': str,            # Last date in training data
    'components': List[str]     # Detected components (trend, seasonality, etc.)
}
```

**Raises**:
- `ValueError`: If data is None, empty, or missing required columns
- `ValueError`: If 'ds' column is not datetime type
- `ValueError`: If 'y' column is not numeric
- `ValueError`: If data has < 2 rows (insufficient for training)

**Edge cases to handle**:
- Missing values (NaN) in 'y' column
- Non-datetime values in 'ds' column
- Duplicate dates in 'ds' column
- Single data point (can't train)

---

### `predict(periods=30, freq='D') -> pd.DataFrame`

Generate forecasts for future time periods.

**Parameters**:
- `periods` (int): Number of future periods to forecast (default: 30)
- `freq` (str): Frequency of predictions ('D'=daily, 'W'=weekly, 'M'=monthly, etc.)

**Returns**: pd.DataFrame with columns:
```python
{
    'ds': datetime,      # Forecast date
    'yhat': float,       # Predicted value
    'yhat_lower': float, # Lower bound of prediction interval
    'yhat_upper': float  # Upper bound of prediction interval
}
```

**Raises**:
- `RuntimeError`: If model not trained yet
- `ValueError`: If periods < 1
- `ValueError`: If freq is invalid

---

### `save(filepath) -> None`

Save trained model to disk.

**Parameters**:
- `filepath` (str): Path to save the model

**Raises**:
- `RuntimeError`: If model not trained yet
- `OSError`: If file cannot be written

---

### `load(filepath) -> TimeSeriesForecaster` (classmethod)

Load trained model from disk.

**Parameters**:
- `filepath` (str): Path to saved model

**Returns**: TimeSeriesForecaster instance with loaded model

**Raises**:
- `FileNotFoundError`: If file doesn't exist
- `OSError`: If file cannot be read or is corrupted

---

## Implementation Requirements

### 1. Input Validation

- Check data is pandas DataFrame
- Verify 'ds' and 'y' columns exist
- Validate 'ds' is datetime type
- Validate 'y' is numeric type
- Handle missing values appropriately
- Ensure sufficient data for training (>= 2 samples)

### 2. Error Handling

- Clear error messages for invalid inputs
- Graceful handling of edge cases
- Proper state management (can't predict before train)

### 3. State Management

- Track whether model is trained
- Store training data metadata
- Proper initialization of Prophet model

### 4. Data Processing

- Convert date columns to proper datetime format if needed
- Handle different date formats gracefully
- Preserve timezone information if present

---

## Test Data

Use this synthetic data for testing:

```python
import pandas as pd
import numpy as np

# Daily data with trend and weekly seasonality
np.random.seed(42)
dates = pd.date_range('2020-01-01', periods=365, freq='D')
trend = np.linspace(100, 150, 365)
weekly = 10 * np.sin(2 * np.pi * np.arange(365) / 7)
noise = np.random.randn(365) * 5

data = pd.DataFrame({
    'ds': dates,
    'y': trend + weekly + noise
})
```

---

## Success Criteria

1. **Functional**: All methods work (train, predict, save, load)
2. **Robust**: Handles edge cases without crashing
3. **Clean API**: Simple, intuitive interface
4. **Well-documented**: Clear docstrings and examples
5. **Tested**: Strategic tests for high-risk areas

---

## Prophet-Specific Considerations

### Prophet Quirks

1. **Requires specific column names**: MUST have 'ds' and 'y' columns
2. **Date format sensitivity**: Needs proper datetime objects
3. **Minimum data requirement**: Needs at least 2 non-null observations
4. **Future dataframe**: Predictions require creating future dates dataframe
5. **Verbose output**: Prophet prints lots of warnings by default

### Wrapper Improvements

The wrapper should:
- Abstract away Prophet's column name requirements (accept any DataFrame with conversion)
- Suppress verbose Prophet output (unless debugging)
- Simplify future dataframe creation (user just specifies periods)
- Provide clear error messages for common mistakes
- Handle timezone-naive and timezone-aware dates consistently

---

## Quality Expectations

Based on 1.610 findings:

- **Method 1**: 70-80/100 (functional but minimal)
- **Method 2**: 70-75/100 (over-engineered, 400-600 lines)
- **Method 3**: 85-90/100 (comprehensive tests, clean code)
- **Method 4**: 90-95/100 (strategic tests, best balance)

**Target winner**: Method 4 (Adaptive TDD)

---

## References

- Prophet Documentation: https://facebook.github.io/prophet/
- Prophet GitHub: https://github.com/facebook/prophet
- spawn-solutions: 1.073-time-series-libraries

---

**Status**: Specification complete
**Next**: Write PREDICTIONS.md before any implementation
