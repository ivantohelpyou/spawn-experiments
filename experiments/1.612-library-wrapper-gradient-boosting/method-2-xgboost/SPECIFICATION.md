# XGBoost Gradient Boosting Classifier Wrapper - Technical Specification

## 1. Overview

This specification defines a wrapper API for XGBoost's gradient boosting classifier that provides a simplified, consistent interface for binary and multi-class classification tasks.

## 2. Architecture

### 2.1 Core Components

- **GradientBoostingClassifier**: Main class wrapping XGBoost
- **Internal State**: Model instance, training metadata, feature count
- **Input Validation Layer**: Comprehensive validation for all inputs
- **Serialization Layer**: Save/load functionality using XGBoost's native format

### 2.2 Dependencies

- `xgboost`: Core ML library
- `numpy`: Array operations and type handling
- `pandas`: DataFrame support (optional input format)
- `typing`: Type hints
- `pathlib`: File path handling

## 3. API Specification

### 3.1 Class: GradientBoostingClassifier

#### 3.1.1 Constructor: `__init__()`

```python
def __init__(self, **xgb_params)
```

**Purpose**: Initialize the classifier with optional XGBoost parameters.

**Parameters**:
- `**xgb_params`: Optional XGBoost parameters (n_estimators, max_depth, learning_rate, etc.)

**State Initialization**:
- `_model`: None (until trained)
- `_n_features`: None (set during training)
- `_classes`: None (set during training)

**Default XGBoost Parameters**:
- `objective`: 'multi:softprob' (handles binary and multi-class)
- `eval_metric`: 'mlogloss'

#### 3.1.2 Method: `train(X, y, **kwargs)`

```python
def train(self, X, y, **kwargs) -> dict
```

**Purpose**: Train the classifier on provided data.

**Parameters**:
- `X`: Features (2D array-like: numpy array, pandas DataFrame, or list of lists)
- `y`: Labels (1D array-like: numpy array, pandas Series, or list)
- `**kwargs`: Additional training parameters (passed to XGBoost)

**Returns**: Dictionary containing:
```python
{
    'n_samples': int,      # Number of training samples
    'n_features': int,     # Number of features
    'n_classes': int,      # Number of unique classes
    'train_accuracy': float # Accuracy on training data (0.0 to 1.0)
}
```

**Validation Rules**:
1. X must not be None
2. y must not be None
3. X must not be empty (len(X) > 0)
4. y must not be empty (len(y) > 0)
5. X and y must have matching first dimension
6. X must be 2D (after conversion)
7. y must be 1D (after conversion)
8. y must contain at least 2 unique classes
9. All elements in X must be numeric

**Error Handling**:
- `ValueError`: For any validation failure (with descriptive message)
- `TypeError`: For non-convertible types

**Implementation Steps**:
1. Convert inputs to numpy arrays
2. Validate all inputs
3. Extract and store unique classes
4. Store number of features
5. Create XGBoost DMatrix from data
6. Train XGBoost classifier
7. Calculate training accuracy
8. Return metrics dictionary

#### 3.1.3 Method: `predict(X)`

```python
def predict(self, X) -> np.ndarray
```

**Purpose**: Predict class labels for samples.

**Parameters**:
- `X`: Features (2D array-like)

**Returns**:
- `np.ndarray`: 1D array of predicted class labels

**Validation Rules**:
1. Model must be trained (raise RuntimeError if not)
2. X must not be None
3. X must not be empty
4. X must be 2D
5. X must have same number of features as training data

**Error Handling**:
- `RuntimeError`: If model not trained yet
- `ValueError`: For validation failures

**Implementation Steps**:
1. Check if model is trained
2. Convert X to numpy array
3. Validate X shape and dimensions
4. Create XGBoost DMatrix
5. Get predictions from model
6. Convert probabilities to class labels
7. Return predicted classes

#### 3.1.4 Method: `predict_proba(X)`

```python
def predict_proba(self, X) -> np.ndarray
```

**Purpose**: Predict class probabilities for samples.

**Parameters**:
- `X`: Features (2D array-like)

**Returns**:
- `np.ndarray`: 2D array of shape (n_samples, n_classes) with probabilities

**Validation Rules**:
- Same as `predict()`

**Error Handling**:
- Same as `predict()`

**Properties**:
- Each row sums to 1.0
- Values are in range [0.0, 1.0]

**Implementation Steps**:
1. Same validation as predict
2. Get probability predictions from XGBoost
3. Ensure probabilities are properly formatted
4. Return probability matrix

#### 3.1.5 Method: `save(filepath)`

```python
def save(self, filepath: str) -> None
```

**Purpose**: Serialize the trained model to disk.

**Parameters**:
- `filepath`: Path where model should be saved (string)

**Returns**: None

**Validation Rules**:
1. Model must be trained (raise RuntimeError if not)
2. filepath must not be None or empty

**Error Handling**:
- `RuntimeError`: If model not trained
- `ValueError`: If filepath is invalid
- `IOError`: If file cannot be written

**File Format**: XGBoost native JSON format

**Saved Data**:
- XGBoost model
- Number of features (stored in model metadata)
- Class labels (stored in model metadata)

#### 3.1.6 Class Method: `load(filepath)`

```python
@classmethod
def load(cls, filepath: str) -> 'GradientBoostingClassifier'
```

**Purpose**: Load a trained model from disk.

**Parameters**:
- `filepath`: Path to saved model file (string)

**Returns**:
- `GradientBoostingClassifier`: New instance with loaded model

**Validation Rules**:
1. filepath must not be None or empty
2. File must exist at filepath

**Error Handling**:
- `FileNotFoundError`: If file doesn't exist
- `ValueError`: If filepath is invalid
- `IOError`: If file cannot be read
- `RuntimeError`: If loaded file is not a valid model

**Implementation Steps**:
1. Validate filepath
2. Check file exists
3. Create new classifier instance
4. Load XGBoost model from file
5. Restore metadata (n_features, classes)
6. Return loaded instance

## 4. Input Type Handling

### 4.1 Supported Input Types for X

1. **NumPy Arrays**: `np.ndarray` (2D)
2. **Pandas DataFrames**: `pd.DataFrame`
3. **Lists**: `list` of lists (converted to numpy array)

### 4.2 Supported Input Types for y

1. **NumPy Arrays**: `np.ndarray` (1D)
2. **Pandas Series**: `pd.Series`
3. **Lists**: `list` (converted to numpy array)

### 4.3 Conversion Strategy

- Use `np.asarray()` for flexible conversion
- Validate shape after conversion
- Ensure numeric dtype for X
- Allow any hashable type for y (will be mapped to integers)

## 5. Classification Type Handling

### 5.1 Binary Classification

- **Detection**: `len(unique_classes) == 2`
- **XGBoost Configuration**: Uses 'multi:softprob' objective
- **Output**: 2D probability array (n_samples, 2)

### 5.2 Multi-class Classification

- **Detection**: `len(unique_classes) > 2`
- **XGBoost Configuration**: Uses 'multi:softprob' objective
- **Output**: 2D probability array (n_samples, n_classes)

### 5.3 Class Label Mapping

- Store original class labels in `_classes` array
- XGBoost internally uses 0, 1, 2, ... indices
- Map back to original labels in `predict()`

## 6. Error Messages

All error messages should be descriptive and actionable:

```python
# Examples:
"X cannot be None"
"X cannot be empty"
"X must be 2-dimensional, got shape {X.shape}"
"y cannot be None"
"y cannot be empty"
"X and y must have the same number of samples. X has {n_samples_X}, y has {n_samples_y}"
"y must contain at least 2 unique classes, got {n_classes}"
"Model has not been trained yet. Call train() before predict()"
"X has {n_features} features, but model was trained with {self._n_features} features"
"File not found: {filepath}"
"Model has not been trained yet. Call train() before saving"
```

## 7. State Management

### 7.1 States

1. **Uninitialized**: After `__init__()`, before `train()`
   - `_model` is None
   - `_n_features` is None
   - `_classes` is None

2. **Trained**: After successful `train()`
   - `_model` is XGBoost Booster instance
   - `_n_features` is set
   - `_classes` is set

### 7.2 State Transitions

- `__init__()` → Uninitialized
- `train()` on Uninitialized → Trained
- `train()` on Trained → Trained (retrains, overwrites)
- `load()` → Trained

### 7.3 State Requirements

- `predict()` requires Trained state
- `predict_proba()` requires Trained state
- `save()` requires Trained state

## 8. Testing Strategy

### 8.1 Test Categories

1. **Initialization Tests**
   - Default initialization
   - Initialization with custom parameters

2. **Training Tests**
   - Basic training with numpy arrays
   - Training with pandas DataFrames
   - Training with lists
   - Binary classification
   - Multi-class classification
   - Input validation (all error cases)
   - Metrics returned correctly

3. **Prediction Tests**
   - Predict without training (error)
   - Predict with valid data
   - Predict with mismatched features (error)
   - Predict with different input types
   - Predict proba without training (error)
   - Predict proba with valid data
   - Verify probabilities sum to 1.0

4. **Serialization Tests**
   - Save without training (error)
   - Save and load round-trip
   - Load non-existent file (error)
   - Predictions match after load

5. **Edge Cases**
   - Empty arrays
   - Single sample
   - Single feature
   - Class labels as strings
   - Class labels as integers
   - Missing values (should fail)

### 8.2 Test Data Patterns

- Simple separable data for basic tests
- XOR-like patterns for non-linear tests
- Unbalanced classes
- Many classes (10+)
- High dimensional data (100+ features)

## 9. Implementation Plan

### Phase 1: Core Structure
1. Create class skeleton
2. Implement `__init__()` with state initialization
3. Add type hints and docstrings

### Phase 2: Training
1. Implement input conversion utilities
2. Implement input validation
3. Implement `train()` method
4. Test with various input types

### Phase 3: Prediction
1. Implement `predict()` method
2. Implement `predict_proba()` method
3. Add state validation
4. Test predictions

### Phase 4: Serialization
1. Implement `save()` method
2. Implement `load()` class method
3. Test round-trip serialization

### Phase 5: Testing
1. Write comprehensive test suite
2. Test all validation rules
3. Test all error conditions
4. Test edge cases

### Phase 6: Refinement
1. Review error messages
2. Add additional validation if needed
3. Performance testing
4. Documentation review

## 10. Performance Considerations

- Use XGBoost's native DMatrix for efficiency
- Avoid unnecessary data copies
- Leverage XGBoost's built-in multi-threading
- Efficient serialization with JSON format

## 11. Future Enhancements (Out of Scope)

- Cross-validation support
- Hyperparameter tuning
- Feature importance extraction
- Early stopping
- Custom evaluation metrics
- GPU support configuration
