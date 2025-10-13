"""
Demo script to verify the API works as specified in the task.
"""

from gradient_boosting_classifier import GradientBoostingClassifier
import numpy as np

print("=" * 60)
print("XGBoost Gradient Boosting Classifier - Demo")
print("=" * 60)

# Initialize
print("\n1. Initializing classifier...")
classifier = GradientBoostingClassifier()
print("   ✓ Classifier created")

# Train on data
print("\n2. Training on sample data...")
X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
y_train = [0, 1, 0, 1]
metrics = classifier.train(X_train, y_train)
print(f"   ✓ Training complete")
print(f"   - Samples: {metrics['n_samples']}")
print(f"   - Features: {metrics['n_features']}")
print(f"   - Classes: {metrics['n_classes']}")
print(f"   - Train Accuracy: {metrics['train_accuracy']:.2%}")

# Make predictions
print("\n3. Making predictions...")
X_test = [[2, 3], [6, 7]]
predictions = classifier.predict(X_test)
print(f"   ✓ Predictions: {predictions}")

probabilities = classifier.predict_proba(X_test)
print(f"   ✓ Probabilities:")
for i, prob in enumerate(probabilities):
    print(f"      Sample {i}: {prob}")

# Save and load
print("\n4. Testing save/load functionality...")
classifier.save('model.json')
print("   ✓ Model saved to 'model.json'")

loaded = GradientBoostingClassifier.load('model.json')
print("   ✓ Model loaded from 'model.json'")

# Verify loaded model works
loaded_predictions = loaded.predict(X_test)
loaded_probabilities = loaded.predict_proba(X_test)
print(f"   ✓ Loaded model predictions: {loaded_predictions}")
print(f"   ✓ Predictions match: {np.array_equal(predictions, loaded_predictions)}")

print("\n" + "=" * 60)
print("Demo completed successfully!")
print("=" * 60)
