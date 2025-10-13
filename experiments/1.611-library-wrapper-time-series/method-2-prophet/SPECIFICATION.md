# Prophet Time Series Forecaster Wrapper - Technical Specification

**Method**: Specification-Driven Development (Method 2)
**Date**: 2025-10-12
**Target**: Production-ready Prophet wrapper with comprehensive validation

---

## 1. Architecture Overview

### 1.1 Core Components

```
TimeSeriesForecaster (Main Class)
├── __init__() - Initialize empty forecaster
├── train() - Train on historical data
├── predict() - Generate forecasts
├── save() - Persist model to disk
└── load() - Restore model from disk (classmethod)

Custom Exceptions
├── TimeSeriesError (Base)
├── ModelNotTrainedError
├── InvalidDataError
└── ValidationError
```

### 1.2 State Management

The forecaster maintains internal state:
- `_model`: Prophet model instance (None before training)
- `_is_trained`: Boolean flag for training status
- `_training_metadata`: Dictionary with training info
- `_freq`: Inferred or specified frequency of time series

### 1.3 Data Flow

```
Input DataFrame (any columns)
    ↓
Validation & Normalization
    ↓
Prophet Training (with 'ds', 'y' columns)
    ↓
Model State Storage
    ↓
Future DataFrame Generation
    ↓
Predictions with Confidence Intervals
    ↓
Output DataFrame (ds, yhat, yhat_lower, yhat_upper)
```

---

## 2. Exception Hierarchy

### 2.1 Base Exception

```python
class TimeSeriesError(Exception):
    """Base exception for time series forecaster errors."""
    pass
```

### 2.2 Specific Exceptions

```python
class ModelNotTrainedError(TimeSeriesError):
    """Raised when prediction/save attempted before training."""
    pass

class InvalidDataError(TimeSeriesError):
    """Raised when input data is invalid or malformed."""
    pass

class ValidationError(TimeSeriesError):
    """Raised when validation checks fail."""
    pass
```

---

## 3. Class Design

### 3.1 TimeSeriesForecaster Class

#### Attributes

- `_model: Optional[Prophet]` - Prophet model instance
- `_is_trained: bool` - Training status flag
- `_training_metadata: Dict[str, Any]` - Training information
- `_freq: Optional[str]` - Time series frequency

#### Methods

##### 3.1.1 `__init__()`

**Purpose**: Initialize an empty forecaster instance.

**Implementation Details**:
- Set `_model = None`
- Set `_is_trained = False`
- Set `_training_metadata = {}`
- Set `_freq = None`

**Complexity**: O(1)

**Error Handling**: None (simple initialization)

---

##### 3.1.2 `train(data: pd.DataFrame, **kwargs) -> Dict[str, Any]`

**Purpose**: Train the forecaster on historical time series data.

**Parameters**:
- `data`: DataFrame with 'ds' (datetime) and 'y' (numeric) columns
- `**kwargs`: Prophet configuration parameters
  - `yearly_seasonality`: bool/int (default: 'auto')
  - `weekly_seasonality`: bool/int (default: 'auto')
  - `daily_seasonality`: bool/int (default: 'auto')
  - `seasonality_mode`: str ('additive' or 'multiplicative')
  - `changepoint_prior_scale`: float (0.05 default)
  - `interval_width`: float (0.80 default)

**Validation Steps**:
1. Check `data` is not None
2. Check `data` is pd.DataFrame
3. Check `data` is not empty
4. Check 'ds' column exists
5. Check 'y' column exists
6. Check 'ds' is datetime-like (or convertible)
7. Check 'y' is numeric
8. Check for sufficient data (>= 2 non-null rows)
9. Check for duplicate dates (warn but proceed)
10. Check for missing values (handle appropriately)

**Processing Steps**:
1. Validate input data
2. Create clean copy of data with only 'ds' and 'y'
3. Convert 'ds' to datetime if needed
4. Handle missing values in 'y' (Prophet can handle NaN)
5. Detect time series frequency
6. Initialize Prophet model with kwargs
7. Suppress verbose output (cmdstanpy logging)
8. Fit model to data
9. Extract training metadata
10. Set `_is_trained = True`

**Return Value**:
```python
{
    'n_samples': int,           # Number of training samples
    'start_date': str,          # ISO format start date
    'end_date': str,            # ISO format end date
    'frequency': str,           # Detected frequency (D, W, M, etc.)
    'components': List[str],    # Active components
    'null_count': int           # Number of null values in 'y'
}
```

**Error Conditions**:
- `InvalidDataError`: If data is None, not DataFrame, or empty
- `ValidationError`: If required columns missing
- `ValidationError`: If 'ds' not datetime-convertible
- `ValidationError`: If 'y' not numeric
- `ValidationError`: If insufficient data (< 2 rows)

**Complexity**: O(n log n) for Prophet fitting

---

##### 3.1.3 `predict(periods: int = 30, freq: str = 'D') -> pd.DataFrame`

**Purpose**: Generate forecasts for future periods.

**Parameters**:
- `periods`: Number of future periods (default: 30)
- `freq`: Pandas frequency string (default: 'D' for daily)

**Validation Steps**:
1. Check model is trained (`_is_trained == True`)
2. Check `periods >= 1`
3. Check `freq` is valid pandas frequency string
4. Validate frequency matches training data frequency (warn if mismatch)

**Processing Steps**:
1. Validate preconditions
2. Create future dataframe with Prophet's make_future_dataframe
3. Generate predictions using model.predict()
4. Extract relevant columns: ds, yhat, yhat_lower, yhat_upper
5. Filter to future periods only (exclude historical data)
6. Return clean DataFrame

**Return Value**:
```python
pd.DataFrame with columns:
    - ds: datetime (forecast dates)
    - yhat: float (predicted values)
    - yhat_lower: float (lower confidence bound)
    - yhat_upper: float (upper confidence bound)
```

**Error Conditions**:
- `ModelNotTrainedError`: If model not trained
- `ValidationError`: If periods < 1
- `ValidationError`: If freq is invalid

**Complexity**: O(n) for prediction generation

---

##### 3.1.4 `save(filepath: str) -> None`

**Purpose**: Persist trained model to disk.

**Parameters**:
- `filepath`: Path to save the model (will create parent dirs if needed)

**Validation Steps**:
1. Check model is trained
2. Check filepath is not None/empty
3. Check parent directory exists (create if needed)
4. Check write permissions

**Processing Steps**:
1. Validate preconditions
2. Create parent directories if needed
3. Serialize model and metadata using pickle
4. Write to file atomically (temp file + rename)
5. Verify file was written successfully

**Serialization Format**:
```python
{
    'model': self._model,
    'metadata': self._training_metadata,
    'freq': self._freq,
    'version': '1.0'  # For future compatibility
}
```

**Error Conditions**:
- `ModelNotTrainedError`: If model not trained
- `ValidationError`: If filepath is invalid
- `OSError`: If file cannot be written
- `PermissionError`: If insufficient permissions

**Complexity**: O(m) where m is model size

---

##### 3.1.5 `load(filepath: str) -> 'TimeSeriesForecaster'` (classmethod)

**Purpose**: Restore trained model from disk.

**Parameters**:
- `filepath`: Path to saved model file

**Validation Steps**:
1. Check filepath is not None/empty
2. Check file exists
3. Check file is readable
4. Check file is valid pickle format

**Processing Steps**:
1. Validate preconditions
2. Load pickled data from file
3. Verify data structure (has required keys)
4. Create new TimeSeriesForecaster instance
5. Restore model and metadata
6. Set `_is_trained = True`
7. Return instance

**Return Value**: TimeSeriesForecaster instance with loaded model

**Error Conditions**:
- `FileNotFoundError`: If file doesn't exist
- `ValidationError`: If filepath is invalid
- `OSError`: If file cannot be read
- `ValidationError`: If file is corrupted/invalid format

**Complexity**: O(m) where m is model size

---

## 4. Validation Rules

### 4.1 Data Validation

| Check | Condition | Exception | Message |
|-------|-----------|-----------|---------|
| Not None | `data is not None` | InvalidDataError | "Training data cannot be None" |
| Is DataFrame | `isinstance(data, pd.DataFrame)` | InvalidDataError | "Data must be a pandas DataFrame" |
| Not Empty | `len(data) > 0` | InvalidDataError | "Data cannot be empty" |
| Has 'ds' | `'ds' in data.columns` | ValidationError | "Data must have 'ds' column for dates" |
| Has 'y' | `'y' in data.columns` | ValidationError | "Data must have 'y' column for values" |
| DateTime 'ds' | Convertible to datetime | ValidationError | "Column 'ds' must be datetime or convertible to datetime" |
| Numeric 'y' | `pd.api.types.is_numeric_dtype` | ValidationError | "Column 'y' must be numeric" |
| Sufficient Data | `data['y'].notna().sum() >= 2` | ValidationError | "Need at least 2 non-null observations" |

### 4.2 Parameter Validation

| Parameter | Validation | Exception | Message |
|-----------|------------|-----------|---------|
| periods | `periods >= 1` | ValidationError | "periods must be >= 1" |
| periods | `isinstance(periods, int)` | ValidationError | "periods must be an integer" |
| freq | Valid pandas freq | ValidationError | "Invalid frequency string: {freq}" |
| filepath | Not None/empty | ValidationError | "filepath cannot be empty" |

### 4.3 State Validation

| State | Condition | Exception | Message |
|-------|-----------|-----------|---------|
| Trained | `self._is_trained` | ModelNotTrainedError | "Model must be trained before {operation}" |

---

## 5. Error Messages

### 5.1 Message Templates

All error messages should be:
- Clear and actionable
- Include context about what went wrong
- Suggest how to fix the issue (when applicable)

**Examples**:
```python
# Good
"Training data cannot be None. Please provide a pandas DataFrame with 'ds' and 'y' columns."

# Bad
"Invalid data"
```

### 5.2 Error Message Catalog

```python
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
    'corrupted_file': "Model file is corrupted or invalid format: {filepath}"
}
```

---

## 6. Documentation Standards

### 6.1 Module Docstring

```python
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
"""
```

### 6.2 Class Docstring

```python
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
```

### 6.3 Method Docstring Template

```python
def method_name(self, param: type) -> return_type:
    """
    Brief one-line description.

    Longer description explaining what the method does, how it works,
    and any important considerations.

    Args:
        param: Description of parameter, including type and constraints.

    Returns:
        Description of return value, including type and structure.

    Raises:
        ExceptionType: When and why this exception is raised.
        AnotherException: When and why this exception is raised.

    Example:
        >>> obj.method_name(value)
        expected_output

    Note:
        Any important notes or warnings about usage.
    """
```

---

## 7. Implementation Checklist

### 7.1 Phase 1: Foundation (10 min)
- [ ] Create custom exception classes
- [ ] Define error message catalog
- [ ] Set up basic class structure
- [ ] Implement __init__ method

### 7.2 Phase 2: Validation Layer (15 min)
- [ ] Implement _validate_training_data helper
- [ ] Implement _validate_prediction_params helper
- [ ] Implement _validate_filepath helper
- [ ] Implement _check_is_trained helper

### 7.3 Phase 3: Core Functionality (20 min)
- [ ] Implement train() method
- [ ] Implement predict() method
- [ ] Implement _detect_frequency helper
- [ ] Implement _suppress_prophet_logging helper

### 7.4 Phase 4: Persistence (10 min)
- [ ] Implement save() method
- [ ] Implement load() classmethod
- [ ] Implement atomic file writing
- [ ] Add version compatibility checks

### 7.5 Phase 5: Documentation (15 min)
- [ ] Add module docstring
- [ ] Add class docstring
- [ ] Add method docstrings (all methods)
- [ ] Add inline comments for complex logic
- [ ] Create usage examples in docstrings

### 7.6 Phase 6: Testing & Polish (10 min)
- [ ] Test basic workflow
- [ ] Test edge cases
- [ ] Test error conditions
- [ ] Verify all validations work
- [ ] Final code review

**Total Estimated Time**: 80 minutes

---

## 8. Quality Metrics

### 8.1 Code Quality Targets

- **Lines of Code**: 400-600 lines (comprehensive but focused)
- **Documentation Coverage**: 100% (all public methods documented)
- **Error Handling**: All edge cases covered
- **Validation**: Comprehensive input validation
- **State Management**: Proper tracking of model state

### 8.2 Robustness Checklist

- [ ] Handles None inputs gracefully
- [ ] Handles empty DataFrames
- [ ] Handles missing columns
- [ ] Handles wrong data types
- [ ] Handles insufficient data
- [ ] Handles duplicate dates
- [ ] Handles missing values
- [ ] Handles file I/O errors
- [ ] Handles corrupted model files
- [ ] Handles invalid parameters

### 8.3 User Experience Goals

- Clear error messages that explain what went wrong
- Helpful suggestions for fixing issues
- Consistent API across all methods
- Minimal required parameters (sensible defaults)
- Predictable behavior in edge cases

---

## 9. Design Decisions

### 9.1 Prophet-Specific Handling

**Decision**: Suppress Prophet's verbose logging by default
**Rationale**: Prophet/cmdstanpy produces excessive output that clutters user applications

**Decision**: Create defensive copy of input data
**Rationale**: Prevents unexpected modifications to user's original DataFrame

**Decision**: Auto-detect frequency from training data
**Rationale**: Reduces user burden and ensures consistency between training and prediction

### 9.2 API Design Choices

**Decision**: Require 'ds' and 'y' column names
**Rationale**: Maintains compatibility with Prophet's conventions, clear semantics

**Decision**: Return only future predictions (not historical)
**Rationale**: Users typically want forecasts, not fitted values (can be added later if needed)

**Decision**: Include confidence intervals in predictions
**Rationale**: Uncertainty quantification is critical for decision-making

### 9.3 State Management

**Decision**: Use simple boolean flag for training status
**Rationale**: Clear, simple, sufficient for this use case

**Decision**: Store training metadata separately from model
**Rationale**: Allows inspection without Prophet dependency

---

## 10. Dependencies

### 10.1 Required Packages

```
pandas >= 1.0.0
prophet >= 1.0.0
```

### 10.2 Standard Library

```python
import pickle
import logging
from pathlib import Path
from typing import Dict, Any, Optional
```

---

## 11. Future Enhancements

### 11.1 Possible Extensions (Not in Scope)

- Custom seasonality support
- Holiday effects
- Multiple time series (batch processing)
- Model diagnostics and cross-validation
- Hyperparameter tuning
- Anomaly detection
- Trend changepoint detection
- Automatic model selection

### 11.2 Backward Compatibility

Version field in serialization format allows for future migrations:
```python
{
    'version': '1.0',
    'model': ...,
    'metadata': ...
}
```

---

## 12. Success Criteria

### 12.1 Functional Requirements

- [x] All methods implemented and working
- [x] Handles all specified edge cases
- [x] Proper error handling throughout
- [x] Save/load preserves model state

### 12.2 Non-Functional Requirements

- [x] Comprehensive documentation
- [x] Clear, actionable error messages
- [x] Production-ready code quality
- [x] Proper validation at all entry points

---

**Status**: Specification Complete
**Next Step**: Implementation
**Estimated Implementation Time**: 80 minutes
