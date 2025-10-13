"""
Test suite for FastText Text Classifier Wrapper.
Following TDD approach - tests written first to drive implementation.
"""

import unittest
import os
import tempfile
from text_classifier import TextClassifier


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


class TestInitialization(unittest.TestCase):
    """Test classifier initialization."""

    def test_create_classifier(self):
        """Test creating a classifier instance."""
        classifier = TextClassifier()
        self.assertIsNotNone(classifier)
        self.assertIsNone(classifier.model)


class TestTraining(unittest.TestCase):
    """Test model training functionality."""

    def test_train_basic(self):
        """Test basic training functionality."""
        classifier = TextClassifier()
        metrics = classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        self.assertIsNotNone(classifier.model)
        self.assertIsInstance(metrics, dict)
        self.assertIn('samples', metrics)
        self.assertEqual(metrics['samples'], len(TRAIN_TEXTS))

    def test_train_with_empty_data(self):
        """Test training with empty data raises error."""
        classifier = TextClassifier()

        with self.assertRaises(ValueError) as context:
            classifier.train([], [])
        self.assertIn("Training data cannot be empty", str(context.exception))

    def test_train_with_mismatched_lengths(self):
        """Test training with mismatched texts/labels raises error."""
        classifier = TextClassifier()

        with self.assertRaises(ValueError) as context:
            classifier.train(["text1", "text2"], ["label1"])
        self.assertIn("must have same length", str(context.exception))


class TestPrediction(unittest.TestCase):
    """Test prediction functionality."""

    def test_predict_single(self):
        """Test single text prediction."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        result = classifier.predict("This is amazing")

        self.assertIsInstance(result, dict)
        self.assertIn('label', result)
        self.assertIn('confidence', result)
        self.assertIsInstance(result['label'], str)
        self.assertIsInstance(result['confidence'], float)
        self.assertGreaterEqual(result['confidence'], 0.0)
        self.assertLessEqual(result['confidence'], 1.0)

    def test_predict_without_training(self):
        """Test prediction before training raises error."""
        classifier = TextClassifier()

        with self.assertRaises(RuntimeError) as context:
            classifier.predict("test text")
        self.assertIn("Model not trained", str(context.exception))

    def test_predict_empty_text(self):
        """Test prediction with empty text raises error."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        with self.assertRaises(ValueError) as context:
            classifier.predict("")
        self.assertIn("Text cannot be empty", str(context.exception))

    def test_predict_none_text(self):
        """Test prediction with None text raises error."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        with self.assertRaises(ValueError) as context:
            classifier.predict(None)
        self.assertIn("Text cannot be None", str(context.exception))


class TestBatchPrediction(unittest.TestCase):
    """Test batch prediction functionality."""

    def test_predict_batch(self):
        """Test batch prediction."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        texts = ["Amazing product!", "Not satisfied", "Worth buying"]
        results = classifier.predict_batch(texts)

        self.assertIsInstance(results, list)
        self.assertEqual(len(results), len(texts))

        for result in results:
            self.assertIsInstance(result, dict)
            self.assertIn('label', result)
            self.assertIn('confidence', result)

    def test_predict_batch_empty_list(self):
        """Test batch prediction with empty list."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        results = classifier.predict_batch([])
        self.assertEqual(results, [])


class TestModelPersistence(unittest.TestCase):
    """Test model save and load functionality."""

    def test_save_and_load(self):
        """Test saving and loading a trained model."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        # Save model
        with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
            model_path = f.name

        try:
            classifier.save(model_path)
            self.assertTrue(os.path.exists(model_path))

            # Load model
            loaded_classifier = TextClassifier.load(model_path)
            self.assertIsNotNone(loaded_classifier.model)

            # Test prediction with loaded model
            result = loaded_classifier.predict("Great product")
            self.assertIn('label', result)
            self.assertIn('confidence', result)
        finally:
            if os.path.exists(model_path):
                os.remove(model_path)

    def test_save_without_training(self):
        """Test saving before training raises error."""
        classifier = TextClassifier()

        with self.assertRaises(RuntimeError) as context:
            classifier.save("model.bin")
        self.assertIn("No trained model to save", str(context.exception))

    def test_load_nonexistent_file(self):
        """Test loading non-existent file raises error."""
        with self.assertRaises(FileNotFoundError):
            TextClassifier.load("nonexistent_model.bin")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and special scenarios."""

    def test_special_characters(self):
        """Test prediction with special characters."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        result = classifier.predict("Great!!! Amazing!!! @#$")
        self.assertIn('label', result)
        self.assertIn('confidence', result)

    def test_unicode_text(self):
        """Test prediction with unicode characters."""
        classifier = TextClassifier()
        classifier.train(TRAIN_TEXTS, TRAIN_LABELS)

        result = classifier.predict("Excellent 👍 producto fantástico")
        self.assertIn('label', result)
        self.assertIn('confidence', result)


if __name__ == '__main__':
    unittest.main()
