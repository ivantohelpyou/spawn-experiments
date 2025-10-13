# Task Specification: Library Wrapper - Text Classification

**Experiment**: 1.610
**Date**: 2025-10-12
**Type**: Library Wrapper Code Generation

---

## Objective

Create a clean, user-friendly Python wrapper around text classification libraries that simplifies common use cases while maintaining flexibility.

---

## Target Libraries

### Library 1: FastText
**Installation**: `pip install fasttext`

**Use Case**: Fast text classification with word embeddings

**Typical Usage** (without wrapper):
```python
import fasttext

# Training requires file format
model = fasttext.train_supervised('data.txt', lr=0.5, epoch=25)

# Prediction
predictions = model.predict('sample text')
label, confidence = predictions[0][0], predictions[1][0]
```

### Library 2: scikit-learn
**Installation**: `pip install scikit-learn`

**Use Case**: Traditional ML text classification

**Typical Usage** (without wrapper):
```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

# Pipeline setup
pipeline = Pipeline([
    ('vectorizer', CountVectorizer()),
    ('classifier', MultinomialNB())
])

# Training
pipeline.fit(X_train, y_train)

# Prediction
predictions = pipeline.predict(X_test)
```

---

## Functional Requirements

### Core Features

**1. Training Interface**
```python
wrapper = TextClassifier(library='fasttext')  # or 'sklearn'
wrapper.train(texts, labels, **optional_params)
```

- Accept list of texts and labels (Python lists, not files)
- Handle data preparation internally
- Support common hyperparameters
- Return training metrics (accuracy, loss, etc.)

**2. Prediction Interface**
```python
result = wrapper.predict(text)
# Returns: {'label': 'category', 'confidence': 0.95}

results = wrapper.predict_batch(texts)
# Returns: List of prediction dicts
```

- Single text prediction
- Batch prediction for efficiency
- Consistent output format across libraries
- Include confidence scores

**3. Model Persistence**
```python
wrapper.save('model.bin')
wrapper = TextClassifier.load('model.bin')
```

- Save trained models to disk
- Load models for inference
- Maintain metadata (library used, training config)

**4. Error Handling**

Handle common failures gracefully:
- Empty training data
- Invalid text inputs (None, empty strings)
- Model not trained yet (predict before train)
- File I/O errors (save/load)
- Library-specific errors with helpful messages

---

### Quality Requirements

**1. API Clarity**
- Intuitive method names
- Clear parameter names
- Sensible defaults
- Type hints

**2. Documentation**
- Docstrings for all public methods
- Usage examples in module docstring
- Parameter descriptions
- Return value specifications

**3. Testing**
- Basic functionality tests (train, predict, save, load)
- Error condition tests
- Edge cases (empty input, special characters)
- Both libraries tested

**4. Code Quality**
- Clean, readable code
- Appropriate error messages
- No code duplication (DRY)
- Separation of concerns

---

## Example API (Target Interface)

```python
from text_classifier import TextClassifier

# Initialize
classifier = TextClassifier(library='fasttext')

# Train
texts = ['good product', 'bad service', 'excellent quality']
labels = ['positive', 'negative', 'positive']

metrics = classifier.train(texts, labels, lr=0.5, epochs=25)
print(f"Training accuracy: {metrics['accuracy']}")

# Predict
result = classifier.predict('great experience')
print(f"Predicted: {result['label']} ({result['confidence']:.2f})")

# Batch predict
results = classifier.predict_batch(['nice', 'terrible', 'ok'])
for text, result in zip(['nice', 'terrible', 'ok'], results):
    print(f"{text}: {result['label']}")

# Save/Load
classifier.save('model.bin')
loaded = TextClassifier.load('model.bin')
```

---

## Non-Functional Requirements

### Performance
- Training should complete in reasonable time (< 30s for small datasets)
- Prediction should be fast (< 100ms for single text)
- Batch prediction should be efficient

### Compatibility
- Python 3.8+
- Works on Linux/Mac/Windows
- Standard library dependencies only (except fasttext/sklearn)

### Maintainability
- Clear code structure
- Modular design
- Easy to extend with new libraries
- Well-commented where complex

---

## Test Dataset

Use this simple dataset for testing:

```python
# Training data
train_texts = [
    "I love this product",
    "This is terrible",
    "Great quality",
    "Waste of money",
    "Highly recommended",
    "Very disappointed",
    "Excellent service",
    "Poor experience"
]

train_labels = [
    "positive",
    "negative",
    "positive",
    "negative",
    "positive",
    "negative",
    "positive",
    "negative"
]

# Test predictions
test_texts = [
    "Amazing product!",
    "Not satisfied",
    "Worth buying"
]
```

---

## Success Criteria

### Must Have
- ✅ Train both FastText and scikit-learn models
- ✅ Predict with consistent interface
- ✅ Save and load models
- ✅ Handle errors gracefully
- ✅ Include basic tests

### Should Have
- ✅ Clear documentation
- ✅ Type hints
- ✅ Batch prediction
- ✅ Training metrics

### Nice to Have
- Validation split (train/val)
- Hyperparameter tuning
- Model evaluation metrics (precision, recall, F1)
- Progress bars for training

---

## Evaluation Criteria

Implementations will be evaluated on:

**1. Functionality (40 points)**
- Works for both libraries (20)
- All core features implemented (20)

**2. Code Quality (30 points)**
- Clean, readable code (10)
- Good structure and organization (10)
- Appropriate error handling (10)

**3. Documentation (15 points)**
- Clear docstrings (10)
- Usage examples (5)

**4. Testing (15 points)**
- Test coverage (10)
- Edge cases handled (5)

**Total**: 100 points

---

## Development Constraints

### Time Limit
- Reasonable time for library wrapper (3-8 minutes per library)
- Focus on core functionality first
- Nice-to-haves can be skipped if time-constrained

### Scope
- Don't implement the ML algorithms (use libraries)
- Don't build a full ML platform (just a simple wrapper)
- Focus on making the libraries easier to use

### Quality
- Prioritize working code over perfect code
- Prioritize error handling over edge cases
- Prioritize clear API over advanced features

---

## Methodology Notes

Different methodologies should approach this differently:

**Method 1 (Immediate)**: Write code quickly, focus on happy path

**Method 2 (Specification-Driven)**: Plan API carefully, comprehensive error handling

**Method 3 (TDD)**: Write tests first, build to pass tests

**Method 4 (Adaptive TDD)**: Assess complexity, test strategically

---

**This specification is complete and ready for implementation!**
