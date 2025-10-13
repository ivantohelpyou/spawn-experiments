#!/usr/bin/env python3
"""
Functional test script for all 8 text classifier implementations.
Tests basic functionality: train, predict, save/load.
"""

import sys
import os
import tempfile

# Test data
TRAIN_TEXTS = [
    "I love this product",
    "This is terrible",
    "Great quality",
    "Waste of money",
    "Highly recommended",
    "Very disappointed",
    "Excellent service",
    "Poor experience"
]

TRAIN_LABELS = [
    "positive",
    "negative",
    "positive",
    "negative",
    "positive",
    "negative",
    "positive",
    "negative"
]

TEST_TEXTS = [
    "Amazing product!",
    "Not satisfied",
    "Worth buying"
]


def test_implementation(impl_dir, impl_name):
    """Test a single implementation."""
    print(f"\n{'='*60}")
    print(f"Testing: {impl_name}")
    print('='*60)

    # Add implementation directory to path
    sys.path.insert(0, impl_dir)

    try:
        # Import the classifier
        from text_classifier import TextClassifier

        # Test 1: Initialize
        print("✓ Import successful")
        classifier = TextClassifier()
        print("✓ Initialization successful")

        # Test 2: Train
        try:
            metrics = classifier.train(TRAIN_TEXTS, TRAIN_LABELS)
            print(f"✓ Training successful - Metrics: {metrics}")
        except Exception as e:
            print(f"✗ Training failed: {e}")
            return False

        # Test 3: Single prediction
        try:
            result = classifier.predict("great product")
            print(f"✓ Single prediction successful - {result}")
            assert 'label' in result, "Missing 'label' key"
            assert 'confidence' in result, "Missing 'confidence' key"
            assert result['label'] in ['positive', 'negative'], "Invalid label"
            assert 0 <= result['confidence'] <= 1, "Confidence out of range"
        except Exception as e:
            print(f"✗ Single prediction failed: {e}")
            return False

        # Test 4: Batch prediction
        try:
            results = classifier.predict_batch(TEST_TEXTS)
            print(f"✓ Batch prediction successful - {len(results)} results")
            assert len(results) == len(TEST_TEXTS), "Wrong number of results"
        except Exception as e:
            print(f"✗ Batch prediction failed: {e}")
            return False

        # Test 5: Save/Load
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as f:
                temp_path = f.name

            classifier.save(temp_path)
            print("✓ Save successful")

            loaded = TextClassifier.load(temp_path)
            print("✓ Load successful")

            # Verify loaded model works
            loaded_result = loaded.predict("great product")
            print(f"✓ Loaded model prediction successful - {loaded_result}")

            # Cleanup
            os.unlink(temp_path)

        except Exception as e:
            print(f"✗ Save/Load failed: {e}")
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.unlink(temp_path)
            return False

        print(f"\n✅ {impl_name}: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ {impl_name}: FAILED - {e}")
        return False
    finally:
        # Clean up sys.path
        sys.path.remove(impl_dir)
        # Remove from modules to allow reimport
        if 'text_classifier' in sys.modules:
            del sys.modules['text_classifier']


def main():
    """Test all implementations."""
    base_dir = os.path.dirname(os.path.abspath(__file__))

    implementations = [
        ('method-1-fasttext', 'Method 1: FastText (Immediate)'),
        ('method-1-sklearn', 'Method 1: sklearn (Immediate)'),
        ('method-2-fasttext', 'Method 2: FastText (Specification-Driven)'),
        ('method-2-sklearn', 'Method 2: sklearn (Specification-Driven)'),
        ('method-3-fasttext', 'Method 3: FastText (TDD)'),
        ('method-3-sklearn', 'Method 3: sklearn (TDD)'),
        ('method-4-fasttext', 'Method 4: FastText (Adaptive TDD)'),
        ('method-4-sklearn', 'Method 4: sklearn (Adaptive TDD)'),
    ]

    results = {}

    for impl_dir, impl_name in implementations:
        impl_path = os.path.join(base_dir, impl_dir)
        if os.path.exists(impl_path):
            results[impl_name] = test_implementation(impl_path, impl_name)
        else:
            print(f"\n❌ {impl_name}: Directory not found at {impl_path}")
            results[impl_name] = False

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for name, status in results.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {name}")

    print(f"\nPassed: {passed}/{total}")

    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
