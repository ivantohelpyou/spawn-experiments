#!/usr/bin/env python3
"""
Demo script for FastText Text Classifier Wrapper.
Shows the complete workflow: train, predict, save, load.
"""

from text_classifier import TextClassifier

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

print("=== FastText Text Classifier Demo ===\n")

# Initialize classifier
print("1. Initializing classifier...")
classifier = TextClassifier()

# Train
print("2. Training model...")
metrics = classifier.train(train_texts, train_labels)
print(f"   Trained on {metrics['samples']} samples")
print(f"   Epochs: {metrics['epochs']}, Learning rate: {metrics['learning_rate']}")

# Single prediction
print("\n3. Single prediction:")
test_text = "Amazing product!"
result = classifier.predict(test_text)
print(f"   Text: '{test_text}'")
print(f"   Prediction: {result['label']} (confidence: {result['confidence']:.4f})")

# Batch prediction
print("\n4. Batch prediction:")
test_texts = ["Not satisfied", "Worth buying", "Terrible quality"]
results = classifier.predict_batch(test_texts)
for text, result in zip(test_texts, results):
    print(f"   '{text}' -> {result['label']} ({result['confidence']:.4f})")

# Save model
print("\n5. Saving model...")
model_path = "/tmp/demo_model.bin"
classifier.save(model_path)
print(f"   Model saved to {model_path}")

# Load model
print("\n6. Loading model...")
loaded_classifier = TextClassifier.load(model_path)
print("   Model loaded successfully")

# Predict with loaded model
print("\n7. Prediction with loaded model:")
result = loaded_classifier.predict("Excellent experience")
print(f"   Text: 'Excellent experience'")
print(f"   Prediction: {result['label']} (confidence: {result['confidence']:.4f})")

print("\n=== Demo complete! ===")
