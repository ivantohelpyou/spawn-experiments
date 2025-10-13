# Running the Test Suite

## Quick Start with uv

### Install Dependencies

```bash
# Create venv and install dependencies
uv venv
uv pip install fasttext scikit-learn

# Note: FastText has numpy 2.x compatibility issues
# If you get numpy copy errors, downgrade:
uv pip install "numpy<2.0" --force-reinstall
```

### Run All Tests

```bash
# Run the comprehensive test suite
python3 test_all_implementations.py
```

### Expected Output

```
============================================================
Testing: Method 1: FastText (Immediate)
============================================================
✓ Import successful
✓ Initialization successful
✗ Training failed: Encountered NaN.

============================================================
Testing: Method 1: sklearn (Immediate)
============================================================
✓ Import successful
✓ Initialization successful
✓ Training successful - Metrics: {'accuracy': 1.0}
✓ Single prediction successful
✓ Batch prediction successful
✓ Save successful
✓ Load successful
✓ Loaded model prediction successful

✅ Method 1: sklearn (Immediate): ALL TESTS PASSED

... [continues for all 8 implementations]

SUMMARY
============================================================
❌ Method 1: FastText (Immediate)
✅ Method 1: sklearn (Immediate)
✅ Method 2: FastText (Specification-Driven)
✅ Method 2: sklearn (Specification-Driven)
✅ Method 3: FastText (TDD)
✅ Method 3: sklearn (TDD)
✅ Method 4: FastText (Adaptive TDD)
✅ Method 4: sklearn (Adaptive TDD)

Passed: 7/8
```

## Individual Implementation Tests

### Method 4 Winners (Recommended)

```bash
# Test FastText winner
cd method-4-fasttext
python3 -m pytest test_text_classifier.py -v

# Test sklearn winner
cd method-4-sklearn
python3 -m pytest test_text_classifier.py -v
```

### Method 3 (Also Excellent)

```bash
cd method-3-fasttext
python3 -m unittest test_text_classifier.py -v

cd method-3-sklearn
python3 -m unittest test_text_classifier.py -v
```

## Install pytest for Method 4

```bash
uv pip install pytest --system
```

## Known Issue

**Method 1 FastText FAILS** with NaN error on small datasets - this is expected and documented in the quality evaluation (scored 48/100).
