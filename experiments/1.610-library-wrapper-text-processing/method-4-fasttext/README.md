# FastText Text Classifier - Method 4 (Adaptive TDD)

Clean, user-friendly wrapper around FastText for text classification.

## Quick Start

```python
from text_classifier import TextClassifier

# Initialize
classifier = TextClassifier()

# Train
texts = ['good product', 'bad service', 'excellent quality']
labels = ['positive', 'negative', 'positive']
metrics = classifier.train(texts, labels)

# Predict
result = classifier.predict('great experience')
print(f"{result['label']}: {result['confidence']:.2f}")

# Batch predict
results = classifier.predict_batch(['nice', 'terrible', 'ok'])

# Save/Load
classifier.save('model.bin')
loaded = TextClassifier.load('model.bin')
```

## Features

- ✅ Simple Python list interface (no file handling needed)
- ✅ Automatic temp file management
- ✅ Comprehensive error handling
- ✅ Consistent output format
- ✅ Type hints and docstrings
- ✅ Strategic test coverage

## API

### `train(texts, labels, **kwargs)`
Train classifier on text data.

**Args:**
- `texts`: List of text strings
- `labels`: List of corresponding labels
- `lr`: Learning rate (default: 0.5)
- `epoch`: Training epochs (default: 25)
- `wordNgrams`: N-gram size (default: 2)
- `dim`: Vector dimension (default: 100)

**Returns:** Dict with metrics (accuracy, samples, precision, recall)

### `predict(text)`
Predict label for single text.

**Returns:** `{'label': str, 'confidence': float}`

### `predict_batch(texts)`
Predict labels for multiple texts.

**Returns:** List of prediction dicts

### `save(path)`
Save trained model to disk.

### `load(path)` (classmethod)
Load model from disk.

## Testing

Run the strategic test suite:
```bash
pytest test_text_classifier.py -v
```

**Test Coverage:**
- 12 strategic tests covering high-risk areas
- 100% pass rate
- Focus: temp cleanup, error handling, save/load, format consistency

## Development Info

- **Method**: Adaptive TDD (Method 4)
- **Lines**: 155 implementation + 115 tests
- **Time**: ~1:39 development time
- **Strategy**: Test high-risk areas only, skip straightforward code
