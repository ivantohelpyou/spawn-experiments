"""
Tests for scikit-learn text classifier wrapper.
Following TDD approach: Tests written FIRST to drive implementation.
"""

import unittest
import os
import tempfile
from text_classifier import TextClassifier


class TestTextClassifierInitialization(unittest.TestCase):
    """Test classifier initialization."""

    def test_init_creates_untrained_classifier(self):
        """Should create classifier in untrained state."""
        classifier = TextClassifier()
        self.assertFalse(classifier._is_trained)

    def test_init_creates_pipeline(self):
        """Should create sklearn pipeline."""
        classifier = TextClassifier()
        self.assertIsNotNone(classifier.pipeline)


class TestTextClassifierTraining(unittest.TestCase):
    """Test training functionality."""

    def setUp(self):
        """Create classifier and sample data."""
        self.classifier = TextClassifier()
        self.train_texts = [
            "I love this product",
            "This is terrible",
            "Great quality",
            "Waste of money",
            "Highly recommended",
            "Very disappointed",
            "Excellent service",
            "Poor experience"
        ]
        self.train_labels = [
            "positive",
            "negative",
            "positive",
            "negative",
            "positive",
            "negative",
            "positive",
            "negative"
        ]

    def test_train_with_valid_data(self):
        """Should train successfully with valid data."""
        metrics = self.classifier.train(self.train_texts, self.train_labels)
        self.assertTrue(self.classifier._is_trained)
        self.assertIsInstance(metrics, dict)
        self.assertIn('accuracy', metrics)

    def test_train_returns_accuracy(self):
        """Should return training accuracy in metrics."""
        metrics = self.classifier.train(self.train_texts, self.train_labels)
        self.assertGreaterEqual(metrics['accuracy'], 0.0)
        self.assertLessEqual(metrics['accuracy'], 1.0)

    def test_train_with_empty_texts(self):
        """Should raise ValueError for empty texts."""
        with self.assertRaises(ValueError):
            self.classifier.train([], self.train_labels)

    def test_train_with_mismatched_lengths(self):
        """Should raise ValueError for mismatched texts and labels."""
        with self.assertRaises(ValueError):
            self.classifier.train(self.train_texts, ["positive", "negative"])

    def test_train_with_none_texts(self):
        """Should raise ValueError for None texts."""
        with self.assertRaises(ValueError):
            self.classifier.train(None, self.train_labels)

    def test_train_with_none_labels(self):
        """Should raise ValueError for None labels."""
        with self.assertRaises(ValueError):
            self.classifier.train(self.train_texts, None)


class TestTextClassifierPrediction(unittest.TestCase):
    """Test prediction functionality."""

    def setUp(self):
        """Create and train classifier."""
        self.classifier = TextClassifier()
        self.train_texts = [
            "I love this product",
            "This is terrible",
            "Great quality",
            "Waste of money",
            "Highly recommended",
            "Very disappointed",
            "Excellent service",
            "Poor experience"
        ]
        self.train_labels = [
            "positive",
            "negative",
            "positive",
            "negative",
            "positive",
            "negative",
            "positive",
            "negative"
        ]
        self.classifier.train(self.train_texts, self.train_labels)

    def test_predict_single_text(self):
        """Should predict single text successfully."""
        result = self.classifier.predict("Amazing product!")
        self.assertIsInstance(result, dict)
        self.assertIn('label', result)
        self.assertIn('confidence', result)

    def test_predict_returns_valid_label(self):
        """Should return label from training set."""
        result = self.classifier.predict("Great experience")
        self.assertIn(result['label'], ['positive', 'negative'])

    def test_predict_returns_valid_confidence(self):
        """Should return confidence between 0 and 1."""
        result = self.classifier.predict("Nice product")
        self.assertGreaterEqual(result['confidence'], 0.0)
        self.assertLessEqual(result['confidence'], 1.0)
        self.assertIsInstance(result['confidence'], float)

    def test_predict_batch(self):
        """Should predict multiple texts."""
        texts = ["Amazing product!", "Not satisfied", "Worth buying"]
        results = self.classifier.predict_batch(texts)
        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertIn('label', result)
            self.assertIn('confidence', result)

    def test_predict_before_training(self):
        """Should raise RuntimeError when predicting before training."""
        untrained = TextClassifier()
        with self.assertRaises(RuntimeError):
            untrained.predict("test text")

    def test_predict_batch_before_training(self):
        """Should raise RuntimeError for batch predict before training."""
        untrained = TextClassifier()
        with self.assertRaises(RuntimeError):
            untrained.predict_batch(["test"])

    def test_predict_with_empty_string(self):
        """Should raise ValueError for empty string."""
        with self.assertRaises(ValueError):
            self.classifier.predict("")

    def test_predict_with_none(self):
        """Should raise ValueError for None input."""
        with self.assertRaises(ValueError):
            self.classifier.predict(None)

    def test_predict_batch_with_empty_list(self):
        """Should raise ValueError for empty list."""
        with self.assertRaises(ValueError):
            self.classifier.predict_batch([])


class TestTextClassifierPersistence(unittest.TestCase):
    """Test model save/load functionality."""

    def setUp(self):
        """Create and train classifier."""
        self.classifier = TextClassifier()
        self.train_texts = [
            "I love this product",
            "This is terrible",
            "Great quality",
            "Waste of money"
        ]
        self.train_labels = ["positive", "negative", "positive", "negative"]
        self.classifier.train(self.train_texts, self.train_labels)
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pkl')
        self.temp_path = self.temp_file.name
        self.temp_file.close()

    def tearDown(self):
        """Clean up temporary file."""
        if os.path.exists(self.temp_path):
            os.remove(self.temp_path)

    def test_save_model(self):
        """Should save model to file."""
        self.classifier.save(self.temp_path)
        self.assertTrue(os.path.exists(self.temp_path))
        self.assertGreater(os.path.getsize(self.temp_path), 0)

    def test_load_model(self):
        """Should load model from file."""
        self.classifier.save(self.temp_path)
        loaded = TextClassifier.load(self.temp_path)
        self.assertTrue(loaded._is_trained)
        self.assertIsNotNone(loaded.pipeline)

    def test_loaded_model_predicts(self):
        """Loaded model should make predictions."""
        self.classifier.save(self.temp_path)
        loaded = TextClassifier.load(self.temp_path)
        result = loaded.predict("Great product")
        self.assertIn('label', result)
        self.assertIn('confidence', result)

    def test_loaded_model_same_predictions(self):
        """Loaded model should make same predictions as original."""
        test_text = "Excellent quality"
        original_result = self.classifier.predict(test_text)

        self.classifier.save(self.temp_path)
        loaded = TextClassifier.load(self.temp_path)
        loaded_result = loaded.predict(test_text)

        self.assertEqual(original_result['label'], loaded_result['label'])
        self.assertAlmostEqual(original_result['confidence'],
                             loaded_result['confidence'], places=5)

    def test_save_untrained_model(self):
        """Should raise RuntimeError when saving untrained model."""
        untrained = TextClassifier()
        with self.assertRaises(RuntimeError):
            untrained.save(self.temp_path)

    def test_load_nonexistent_file(self):
        """Should raise FileNotFoundError for nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            TextClassifier.load("/nonexistent/path/model.pkl")

    def test_save_with_invalid_path(self):
        """Should raise OSError for invalid path."""
        with self.assertRaises(OSError):
            self.classifier.save("/invalid/nonexistent/directory/model.pkl")


class TestTextClassifierEdgeCases(unittest.TestCase):
    """Test edge cases and special scenarios."""

    def setUp(self):
        """Create classifier."""
        self.classifier = TextClassifier()

    def test_train_with_single_class(self):
        """Should handle training with only one class label."""
        texts = ["good", "great", "excellent"]
        labels = ["positive", "positive", "positive"]
        # MultinomialNB requires at least 2 classes
        with self.assertRaises(ValueError):
            self.classifier.train(texts, labels)

    def test_predict_special_characters(self):
        """Should handle text with special characters."""
        texts = ["good!", "bad@#$", "ok..."]
        labels = ["positive", "negative", "positive"]
        self.classifier.train(texts, labels)

        result = self.classifier.predict("test!@#$%")
        self.assertIn('label', result)
        self.assertIn('confidence', result)

    def test_predict_unicode_text(self):
        """Should handle unicode text."""
        texts = ["good", "bad", "ok"]
        labels = ["positive", "negative", "positive"]
        self.classifier.train(texts, labels)

        result = self.classifier.predict("café résumé")
        self.assertIn('label', result)


if __name__ == '__main__':
    unittest.main()
