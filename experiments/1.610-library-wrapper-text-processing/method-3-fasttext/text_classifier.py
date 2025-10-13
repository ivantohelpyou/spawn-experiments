"""
FastText Text Classifier Wrapper.
A clean, user-friendly wrapper around FastText for text classification.

Example usage:
    >>> classifier = TextClassifier()
    >>> metrics = classifier.train(texts, labels)
    >>> result = classifier.predict("sample text")
    >>> print(result)  # {'label': 'category', 'confidence': 0.95}
"""

import fasttext
import tempfile
import os
from typing import List, Dict, Optional


class TextClassifier:
    """
    A simple wrapper around FastText for text classification.

    Provides an intuitive interface for training, prediction, and model persistence.
    """

    def __init__(self):
        """Initialize the text classifier."""
        self.model: Optional[fasttext.FastText._FastText] = None

    def train(
        self,
        texts: List[str],
        labels: List[str],
        lr: float = 0.5,
        epoch: int = 25,
        wordNgrams: int = 2
    ) -> Dict[str, any]:
        """
        Train the classifier with the given texts and labels.

        Args:
            texts: List of text samples for training
            labels: List of corresponding labels
            lr: Learning rate (default: 0.5)
            epoch: Number of training epochs (default: 25)
            wordNgrams: Max length of word n-grams (default: 2)

        Returns:
            Dictionary containing training metrics

        Raises:
            ValueError: If texts/labels are empty or have mismatched lengths
        """
        # Validate input
        if not texts or not labels:
            raise ValueError("Training data cannot be empty")

        if len(texts) != len(labels):
            raise ValueError("Texts and labels must have same length")

        # Create temporary file for FastText format
        with tempfile.NamedTemporaryFile(
            mode='w',
            encoding='utf-8',
            delete=False,
            suffix='.txt'
        ) as f:
            temp_file = f.name
            # Write data in FastText format: __label__<label> text
            for text, label in zip(texts, labels):
                f.write(f"__label__{label} {text}\n")

        try:
            # Train model
            self.model = fasttext.train_supervised(
                temp_file,
                lr=lr,
                epoch=epoch,
                wordNgrams=wordNgrams,
                verbose=0  # Suppress FastText output
            )

            # Return metrics
            return {
                'samples': len(texts),
                'epochs': epoch,
                'learning_rate': lr
            }
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def predict(self, text: str) -> Dict[str, any]:
        """
        Predict the label for a single text.

        Args:
            text: Text to classify

        Returns:
            Dictionary with 'label' and 'confidence' keys

        Raises:
            RuntimeError: If model has not been trained
            ValueError: If text is empty or None
        """
        # Validate model
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        # Validate input
        if text is None:
            raise ValueError("Text cannot be None")

        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        # Make prediction
        labels, confidences = self.model.predict(text)

        # Extract and clean label (remove __label__ prefix)
        label = labels[0].replace('__label__', '')
        confidence = float(confidences[0])

        return {
            'label': label,
            'confidence': confidence
        }

    def predict_batch(self, texts: List[str]) -> List[Dict[str, any]]:
        """
        Predict labels for multiple texts.

        Args:
            texts: List of texts to classify

        Returns:
            List of prediction dictionaries

        Raises:
            RuntimeError: If model has not been trained
        """
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        if not texts:
            return []

        results = []
        for text in texts:
            # Use single predict method for consistency
            result = self.predict(text)
            results.append(result)

        return results

    def save(self, path: str) -> None:
        """
        Save the trained model to disk.

        Args:
            path: File path to save the model

        Raises:
            RuntimeError: If no model has been trained
        """
        if self.model is None:
            raise RuntimeError("No trained model to save. Train the model first.")

        self.model.save_model(path)

    @classmethod
    def load(cls, path: str) -> 'TextClassifier':
        """
        Load a trained model from disk.

        Args:
            path: File path to load the model from

        Returns:
            TextClassifier instance with loaded model

        Raises:
            FileNotFoundError: If the model file does not exist
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"Model file not found: {path}")

        classifier = cls()
        classifier.model = fasttext.load_model(path)

        return classifier
