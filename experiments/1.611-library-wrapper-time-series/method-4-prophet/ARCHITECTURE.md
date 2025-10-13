# Architecture & Design - Prophet Time Series Forecaster

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Application                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Simple API
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              TimeSeriesForecaster (Wrapper)                 │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Responsibilities:                                  │    │
│  │  • Input validation                                 │    │
│  │  • State management                                 │    │
│  │  • Error handling                                   │    │
│  │  • API simplification                               │    │
│  │  • Model persistence                                │    │
│  └────────────────────────────────────────────────────┘    │
│                            │                                 │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Public API:                                        │    │
│  │  • __init__()                                       │    │
│  │  • train(data, **kwargs) -> dict                    │    │
│  │  • predict(periods, freq) -> DataFrame              │    │
│  │  • save(filepath)                                   │    │
│  │  • load(filepath) -> TimeSeriesForecaster           │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Validated data
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Facebook Prophet                          │
│  (Time Series Forecasting Library)                          │
└─────────────────────────────────────────────────────────────┘
```

## Component Design

### TimeSeriesForecaster Class

```python
class TimeSeriesForecaster:
    # Internal State
    _model: Optional[Prophet]           # Prophet model instance
    _is_trained: bool                   # Training state flag
    _training_metadata: Optional[Dict]  # Training information

    # Public Methods
    __init__()                          # Initialize empty forecaster
    train(data, **kwargs) -> dict       # Train on historical data
    predict(periods, freq) -> DataFrame # Generate forecasts
    save(filepath)                      # Serialize model
    load(filepath) -> Self              # Deserialize model

    # Private Methods
    _get_model_components() -> List[str] # Extract component info
```

## Data Flow

### Training Flow

```
User Data
   │
   ├─→ Validate DataFrame type
   │      ├─→ Not DataFrame? → ValueError
   │      └─→ Is DataFrame ✓
   │
   ├─→ Check 'ds' column exists
   │      ├─→ Missing? → ValueError
   │      └─→ Exists ✓
   │
   ├─→ Check 'y' column exists
   │      ├─→ Missing? → ValueError
   │      └─→ Exists ✓
   │
   ├─→ Validate 'ds' is datetime
   │      ├─→ Not datetime? → ValueError
   │      └─→ Is datetime ✓
   │
   ├─→ Validate 'y' is numeric
   │      ├─→ Not numeric? → ValueError
   │      └─→ Is numeric ✓
   │
   ├─→ Check row count >= 2
   │      ├─→ < 2 rows? → ValueError
   │      └─→ Sufficient data ✓
   │
   ├─→ Create Prophet model
   │
   ├─→ Train model (Prophet.fit())
   │
   ├─→ Set _is_trained = True
   │
   └─→ Return training metrics
```

### Prediction Flow

```
User Request (periods, freq)
   │
   ├─→ Check _is_trained flag
   │      ├─→ False? → RuntimeError
   │      └─→ True ✓
   │
   ├─→ Validate periods >= 1
   │      ├─→ < 1? → ValueError
   │      └─→ Valid ✓
   │
   ├─→ Create future dataframe
   │   (Prophet.make_future_dataframe())
   │
   ├─→ Generate predictions
   │   (Prophet.predict())
   │
   ├─→ Extract future predictions
   │   (last 'periods' rows)
   │
   └─→ Return DataFrame with:
       • ds: datetime
       • yhat: prediction
       • yhat_lower: lower bound
       • yhat_upper: upper bound
```

### Save/Load Flow

```
Save:
  Model Instance
     │
     ├─→ Check _is_trained
     │      ├─→ False? → RuntimeError
     │      └─→ True ✓
     │
     ├─→ Package: {model, metadata}
     │
     └─→ Pickle to file

Load:
  Filepath
     │
     ├─→ Check file exists
     │      ├─→ No? → FileNotFoundError
     │      └─→ Exists ✓
     │
     ├─→ Unpickle from file
     │
     ├─→ Create new instance
     │
     ├─→ Restore: _model, _metadata
     │
     ├─→ Set _is_trained = True
     │
     └─→ Return instance
```

## Error Handling Strategy

### Validation Layers

```
Layer 1: Type Validation
  └─→ Ensures correct Python types
      (DataFrame, int, str)

Layer 2: Schema Validation
  └─→ Ensures required columns exist
      ('ds', 'y')

Layer 3: Type Column Validation
  └─→ Ensures correct column types
      (datetime, numeric)

Layer 4: Data Quality Validation
  └─→ Ensures sufficient data
      (>= 2 rows)

Layer 5: State Validation
  └─→ Ensures proper method ordering
      (train before predict)

Layer 6: Parameter Validation
  └─→ Ensures valid parameters
      (periods >= 1, valid freq)
```

### Error Messages

All errors provide:
1. **What went wrong** - Clear problem description
2. **What was expected** - Correct format/value
3. **How to fix** - Actionable guidance (when applicable)

Examples:
- "Data must be a pandas DataFrame"
- "DataFrame must contain 'ds' column (datetime)"
- "Column 'y' must be numeric type"
- "Model not trained. Call train() first"

## State Machine

```
┌─────────────┐
│  Created    │ ──────────────────┐
│ (untrained) │                   │
└─────────────┘                   │
      │                           │
      │ train()                   │
      ▼                           │
┌─────────────┐                   │
│   Trained   │                   │
│             │                   │
└─────────────┘                   │
      │                           │
      ├────→ predict() ─────→ [returns data]
      │                           │
      ├────→ save() ──────→ [writes file]
      │                           │
      └────→ train() ──────→ [re-train]
                                  │
                                  │
                          load() ─┘
                        [from file]
```

### State Transitions

1. **Created → Trained**: `train()` succeeds
2. **Trained → Trained**: `train()` again (re-trains)
3. **File → Trained**: `load()` succeeds
4. **Trained → File**: `save()` succeeds

### Invalid Transitions (Prevented)

- **Created → Predict**: RuntimeError
- **Created → Save**: RuntimeError

## Design Patterns Used

### 1. Facade Pattern
- **Purpose**: Simplify Prophet's complex API
- **Implementation**: TimeSeriesForecaster wraps Prophet
- **Benefit**: Users don't need to know Prophet internals

### 2. Guard Clauses
- **Purpose**: Fail fast with validation
- **Implementation**: Early validation checks in each method
- **Benefit**: Clear error messages, prevents cascading failures

### 3. State Pattern (Implicit)
- **Purpose**: Manage trained/untrained states
- **Implementation**: `_is_trained` flag with validation
- **Benefit**: Prevents misuse (predict before train)

### 4. Builder Pattern (Implicit)
- **Purpose**: Flexible model configuration
- **Implementation**: `**kwargs` passed to Prophet
- **Benefit**: Future-proof, extensible

## Testing Strategy Alignment

### High-Risk Areas → Test Focus

```
State Management (CRITICAL)
  ├─→ 2 strategic tests
  └─→ Prevents: Runtime crashes

DataFrame Validation (CRITICAL)
  ├─→ 5 strategic tests
  └─→ Prevents: Cryptic Prophet errors

Edge Cases (HIGH)
  ├─→ 5 strategic tests
  └─→ Prevents: Boundary failures

Save/Load (MEDIUM)
  ├─→ 2 strategic tests
  └─→ Prevents: Data loss

Happy Path (MEDIUM)
  ├─→ 3 strategic tests
  └─→ Prevents: API contract breaks
```

### Test Coverage by Component

```
TimeSeriesForecaster
├── __init__()
│   └─→ [Tested implicitly in all tests]
│
├── train()
│   ├─→ Type validation: 3 tests
│   ├─→ Schema validation: 2 tests
│   ├─→ Data validation: 3 tests
│   └─→ Happy path: 2 tests
│
├── predict()
│   ├─→ State validation: 1 test
│   ├─→ Parameter validation: 2 tests
│   └─→ Happy path: 2 tests
│
├── save()
│   ├─→ State validation: 1 test
│   └─→ Persistence: 1 test
│
└── load()
    ├─→ File validation: 1 test
    └─→ Persistence: 1 test
```

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `__init__()` | O(1) | Constant time initialization |
| `train()` | O(n) | Prophet training (dominated by Stan) |
| `predict()` | O(p) | p = number of periods |
| `save()` | O(n) | Pickle serialization |
| `load()` | O(n) | Pickle deserialization |

### Space Complexity

| Component | Memory | Notes |
|-----------|--------|-------|
| Model | O(n) | Stores training data in Prophet |
| Metadata | O(1) | Small dictionary |
| Predictions | O(p) | p = periods predicted |

### Scalability

- **Training**: Handles 100-100,000 observations efficiently
- **Prediction**: Fast for typical horizons (30-365 periods)
- **Memory**: Modest (Prophet model + metadata)

## Dependencies

```
Core Dependencies:
├── pandas (DataFrames)
├── prophet (Forecasting)
└── pickle (Serialization)

Development Dependencies:
├── pytest (Testing)
└── numpy (Test data generation)
```

## Future Enhancements

### Potential Additions (Priority Order)

1. **Async Support** (HIGH)
   - Long training times benefit from async
   - Add `async def train_async()`

2. **Batch Predictions** (MEDIUM)
   - Multiple prediction horizons at once
   - Add `predict_batch(periods_list)`

3. **Model Versioning** (MEDIUM)
   - Track model versions in metadata
   - Add `version` field

4. **Prediction Caching** (LOW)
   - Cache predictions for repeated calls
   - Add LRU cache decorator

5. **Custom Metrics** (LOW)
   - Allow user-defined evaluation metrics
   - Add `evaluate(test_data, metrics)`

## Conclusion

The architecture prioritizes:
- **Simplicity**: Clean API, minimal concepts
- **Robustness**: Comprehensive validation
- **Maintainability**: Clear structure, focused tests
- **Extensibility**: Easy to add features

This design successfully abstracts Prophet's complexity while maintaining production-grade quality and reliability.
