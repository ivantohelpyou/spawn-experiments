# Task Specification: XGBoost Gradient Boosting Wrapper

**Experiment**: 1.612
**Target Library**: XGBoost (Extreme Gradient Boosting)
**Task**: Create a clean, user-friendly wrapper for XGBoost classification

---

## Requirements

### Core Functionality

The wrapper must provide a simplified API for XGBoost gradient boosting:

```python
from gradient_boosting_classifier import GradientBoostingClassifier

# Initialize
classifier = GradientBoostingClassifier()

# Train on data
X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
y_train = [0, 1, 0, 1]
metrics = classifier.train(X_train, y_train)

# Make predictions
X_test = [[2, 3], [6, 7]]
predictions = classifier.predict(X_test)  # Returns: [0, 1]
probabilities = classifier.predict_proba(X_test)  # Returns: [[0.8, 0.2], [0.3, 0.7]]

# Save and load
classifier.save('model.json')
loaded = GradientBoostingClassifier.load('model.json')
```

---

## API Specification

### `GradientBoostingClassifier()`

Initialize an empty gradient boosting classifier.

**Returns**: GradientBoostingClassifier instance

---

### `train(X, y, **kwargs) -> dict`

Train the classifier on labeled data.

**Parameters**:
- `X` (array-like): Training features (2D array, DataFrame, or list)
  - Shape: (n_samples, n_features)
  - Can be: numpy array, pandas DataFrame, list of lists
- `y` (array-like): Training labels (1D array, Series, or list)
  - Shape: (n_samples,)
  - Can be: numpy array, pandas Series, list
- `**kwargs`: Optional XGBoost parameters:
  - `max_depth` (int): Maximum tree depth (default: 6)
  - `learning_rate` (float): Learning rate (default: 0.3)
  - `n_estimators` (int): Number of boosting rounds (default: 100)
  - `objective` (str): Loss function (default: 'binary:logistic')

**Returns**: Dictionary with training metrics:
```python
{
    'n_samples': int,           # Number of training samples
    'n_features': int,          # Number of features
    'n_classes': int,           # Number of unique classes
    'train_accuracy': float     # Training accuracy (0.0-1.0)
}
```

**Raises**:
- `ValueError`: If X or y is None, empty, or mismatched shapes
- `ValueError`: If y has < 2 unique classes
- `ValueError`: If X is not 2D
- `ValueError`: If X/y have incompatible types

**Edge cases to handle**:
- Single feature (X is 2D with shape (n, 1))
- Binary classification (2 classes)
- Multi-class classification (>2 classes)
- Different data types (numpy, pandas, lists)
- Missing values (NaN) should raise clear error

---

### `predict(X) -> np.ndarray`

Predict class labels for samples.

**Parameters**:
- `X` (array-like): Test features (2D array, DataFrame, or list)
  - Shape: (n_samples, n_features)
  - Must have same number of features as training data

**Returns**: np.ndarray of predicted class labels
- Shape: (n_samples,)
- Values: Class labels from training data

**Raises**:
- `RuntimeError`: If model not trained yet
- `ValueError`: If X is None or empty
- `ValueError`: If X has wrong number of features
- `ValueError`: If X is not 2D

---

### `predict_proba(X) -> np.ndarray`

Predict class probabilities for samples.

**Parameters**:
- `X` (array-like): Test features (2D array, DataFrame, or list)

**Returns**: np.ndarray of class probabilities
- Shape: (n_samples, n_classes)
- Values: Probabilities for each class (sum to 1.0 per sample)

**Raises**:
- `RuntimeError`: If model not trained yet
- `ValueError`: If X is None or empty
- `ValueError`: If X has wrong number of features

---

### `save(filepath) -> None`

Save trained model to disk in JSON format.

**Parameters**:
- `filepath` (str): Path to save the model (should end with .json)

**Raises**:
- `RuntimeError`: If model not trained yet
- `OSError`: If file cannot be written

**Notes**:
- Uses XGBoost's native JSON format for portability
- Saves model structure and all parameters
- File is human-readable JSON

---

### `load(filepath) -> GradientBoostingClassifier` (classmethod)

Load trained model from disk.

**Parameters**:
- `filepath` (str): Path to saved model file

**Returns**: GradientBoostingClassifier instance with loaded model

**Raises**:
- `FileNotFoundError`: If file doesn't exist
- `OSError`: If file cannot be read or is corrupted

---

## Implementation Requirements

### 1. Input Validation

- Check X and y are not None or empty
- Validate X is 2D (n_samples, n_features)
- Validate y is 1D (n_samples,)
- Ensure X and y have compatible shapes
- Check y has at least 2 unique classes
- Accept multiple data types (numpy, pandas, lists)

### 2. Data Conversion

- Convert lists to numpy arrays
- Convert pandas DataFrame/Series to numpy arrays
- Ensure proper dtypes (float for X, int for y)
- Handle feature names (if DataFrame)

### 3. Error Handling

- Clear error messages for invalid inputs
- Graceful handling of edge cases
- Proper state management (can't predict before train)
- XGBoost-specific error handling

### 4. State Management

- Track whether model is trained
- Store training metadata (n_features, classes_)
- Proper initialization of XGBoost model

---

## Test Data

Use this synthetic data for testing:

```python
import numpy as np

# Binary classification
np.random.seed(42)
X_train = np.random.randn(100, 5)
y_train = (X_train[:, 0] + X_train[:, 1] > 0).astype(int)

X_test = np.random.randn(20, 5)
y_test = (X_test[:, 0] + X_test[:, 1] > 0).astype(int)

# Multi-class classification
X_multi = np.random.randn(150, 4)
y_multi = ((X_multi[:, 0] + X_multi[:, 1]) > 0).astype(int) + \
          ((X_multi[:, 2] + X_multi[:, 3]) > 0).astype(int)
```

---

## Success Criteria

1. **Functional**: All methods work (train, predict, predict_proba, save, load)
2. **Robust**: Handles edge cases without crashing
3. **Clean API**: Simple, intuitive interface
4. **Well-documented**: Clear docstrings and examples
5. **Tested**: Strategic tests for high-risk areas

---

## XGBoost-Specific Considerations

### XGBoost Quirks

1. **Booster object**: XGBoost uses internal Booster objects
2. **DMatrix format**: Native format is DMatrix (optional for wrapper)
3. **Parameter complexity**: 100+ parameters available
4. **Multi-class handling**: Automatic with 'multi:softprob' objective
5. **JSON format**: Recommended for model serialization (portable)

### Wrapper Improvements

The wrapper should:
- Abstract away XGBoost's Booster/DMatrix complexity
- Provide sklearn-like interface (fit/predict pattern)
- Handle binary and multi-class automatically
- Use sensible defaults for parameters
- Simplify model persistence (JSON format)
- Provide clear error messages for common mistakes

---

## Quality Expectations

Based on 1.610-1.611 patterns:

- **Method 1**: 65-70/100 (functional but minimal)
- **Method 2**: 75-85/100 (over-engineered, 30-60 min development)
- **Method 3**: 90-94/100 (comprehensive tests, clean code)
- **Method 4**: 93-97/100 (strategic tests, best balance)

**Target winner**: Method 4 (Adaptive TDD)

---

## References

- XGBoost Documentation: https://xgboost.readthedocs.io/
- XGBoost Python API: https://xgboost.readthedocs.io/en/latest/python/python_api.html
- spawn-solutions: 1.074-gradient-boosting

---

**Status**: Specification complete
**Next**: Write PREDICTIONS.md before any implementation
