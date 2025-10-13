"""
FastText Text Classifier Wrapper
Method 1: Immediate Implementation
Simple wrapper around fasttext library for text classification
"""

import fasttext
import tempfile
import os


class TextClassifier:
    """Simple wrapper for FastText text classification"""

    def __init__(self):
        self.model = None
        self._temp_file = None

    def train(self, texts, labels, **params):
        """Train the classifier

        Args:
            texts: List of text strings
            labels: List of label strings
            **params: FastText parameters (lr, epoch, etc.)

        Returns:
            dict with training metrics
        """
        # FastText needs a file, so create temp file
        self._temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt')

        # Write data in FastText format: __label__<label> <text>
        for text, label in zip(texts, labels):
            self._temp_file.write(f'__label__{label} {text}\n')
        self._temp_file.close()

        # Train model
        self.model = fasttext.train_supervised(
            self._temp_file.name,
            **params
        )

        # Get training metrics
        result = self.model.test(self._temp_file.name)
        accuracy = result[1]  # FastText returns (n_samples, precision, recall)

        return {'accuracy': accuracy}

    def predict(self, text):
        """Predict label for single text

        Args:
            text: Text string to classify

        Returns:
            dict with label and confidence
        """
        if self.model is None:
            raise ValueError("Model not trained yet")

        labels, confidences = self.model.predict(text)

        # Clean up label (remove __label__ prefix)
        label = labels[0].replace('__label__', '')
        confidence = float(confidences[0])

        return {'label': label, 'confidence': confidence}

    def predict_batch(self, texts):
        """Predict labels for multiple texts

        Args:
            texts: List of text strings

        Returns:
            List of dicts with label and confidence
        """
        results = []
        for text in texts:
            results.append(self.predict(text))
        return results

    def save(self, path):
        """Save model to disk"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        self.model.save_model(path)

    @classmethod
    def load(cls, path):
        """Load model from disk"""
        classifier = cls()
        classifier.model = fasttext.load_model(path)
        return classifier

    def __del__(self):
        """Cleanup temp file"""
        if self._temp_file and os.path.exists(self._temp_file.name):
            os.unlink(self._temp_file.name)
