"""
Scikit-learn Text Classifier Wrapper

A clean, user-friendly wrapper around scikit-learn's text classification
pipeline that simplifies common use cases.

Example usage:
    classifier = TextClassifier()

    # Train
    texts = ['good product', 'bad service', 'excellent quality']
    labels = ['positive', 'negative', 'positive']
    metrics = classifier.train(texts, labels)

    # Predict
    result = classifier.predict('great experience')
    print(f"Label: {result['label']}, Confidence: {result['confidence']}")

    # Batch predict
    results = classifier.predict_batch(['nice', 'terrible', 'ok'])

    # Save/Load
    classifier.save('model.pkl')
    loaded = TextClassifier.load('model.pkl')
"""

import pickle
import os
from typing import List, Dict, Union
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


class TextClassifier:
    """
    Wrapper for scikit-learn text classification pipeline.

    Uses CountVectorizer for feature extraction and MultinomialNB for
    classification. Provides a simple interface for training, prediction,
    and model persistence.
    """

    def __init__(self):
        """Initialize the text classifier with an untrained pipeline."""
        self.pipeline = Pipeline([
            ('vectorizer', CountVectorizer()),
            ('classifier', MultinomialNB())
        ])
        self._is_trained = False

    def train(self, texts: List[str], labels: List[str]) -> Dict[str, float]:
        """
        Train the classifier on text data.

        Args:
            texts: List of text strings to train on
            labels: List of corresponding labels

        Returns:
            Dictionary containing training metrics:
                - accuracy: Training accuracy (0.0 to 1.0)

        Raises:
            ValueError: If texts or labels are None, empty, or mismatched lengths
            ValueError: If only one class label is provided (requires >= 2)
        """
        # Validate inputs
        if texts is None:
            raise ValueError("texts cannot be None")
        if labels is None:
            raise ValueError("labels cannot be None")
        if len(texts) == 0:
            raise ValueError("texts cannot be empty")
        if len(labels) == 0:
            raise ValueError("labels cannot be empty")
        if len(texts) != len(labels):
            raise ValueError(
                f"texts and labels must have same length: "
                f"got {len(texts)} texts and {len(labels)} labels"
            )

        # Check for single class
        unique_labels = set(labels)
        if len(unique_labels) < 2:
            raise ValueError(
                f"Training requires at least 2 different class labels, "
                f"got {len(unique_labels)}"
            )

        # Train the pipeline
        self.pipeline.fit(texts, labels)
        self._is_trained = True

        # Calculate training accuracy
        accuracy = self.pipeline.score(texts, labels)

        return {'accuracy': accuracy}

    def predict(self, text: str) -> Dict[str, Union[str, float]]:
        """
        Predict the label for a single text.

        Args:
            text: Text string to classify

        Returns:
            Dictionary containing:
                - label: Predicted class label
                - confidence: Confidence score (0.0 to 1.0)

        Raises:
            RuntimeError: If model is not trained yet
            ValueError: If text is None or empty
        """
        # Check if trained
        if not self._is_trained:
            raise RuntimeError(
                "Model must be trained before making predictions. "
                "Call train() first."
            )

        # Validate input
        if text is None:
            raise ValueError("text cannot be None")
        if not isinstance(text, str):
            raise ValueError(f"text must be a string, got {type(text)}")
        if len(text.strip()) == 0:
            raise ValueError("text cannot be empty")

        # Predict with pipeline
        # Wrap single text in list for pipeline
        predicted_label = self.pipeline.predict([text])[0]

        # Get confidence score from predict_proba
        probabilities = self.pipeline.predict_proba([text])[0]
        confidence = float(max(probabilities))

        return {
            'label': predicted_label,
            'confidence': confidence
        }

    def predict_batch(self, texts: List[str]) -> List[Dict[str, Union[str, float]]]:
        """
        Predict labels for multiple texts.

        Args:
            texts: List of text strings to classify

        Returns:
            List of prediction dictionaries, each containing:
                - label: Predicted class label
                - confidence: Confidence score (0.0 to 1.0)

        Raises:
            RuntimeError: If model is not trained yet
            ValueError: If texts is empty
        """
        # Check if trained
        if not self._is_trained:
            raise RuntimeError(
                "Model must be trained before making predictions. "
                "Call train() first."
            )

        # Validate input
        if not texts or len(texts) == 0:
            raise ValueError("texts cannot be empty")

        # Predict for all texts at once
        predicted_labels = self.pipeline.predict(texts)
        probabilities = self.pipeline.predict_proba(texts)

        # Build result list
        results = []
        for label, probs in zip(predicted_labels, probabilities):
            results.append({
                'label': label,
                'confidence': float(max(probs))
            })

        return results

    def save(self, filepath: str) -> None:
        """
        Save the trained model to disk.

        Args:
            filepath: Path where the model should be saved

        Raises:
            RuntimeError: If model is not trained yet
            OSError: If the file cannot be written
        """
        if not self._is_trained:
            raise RuntimeError(
                "Cannot save untrained model. Call train() first."
            )

        # Validate directory exists
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            raise OSError(f"Directory does not exist: {directory}")

        # Save model using pickle
        try:
            with open(filepath, 'wb') as f:
                pickle.dump({
                    'pipeline': self.pipeline,
                    '_is_trained': self._is_trained
                }, f)
        except Exception as e:
            raise OSError(f"Failed to save model: {str(e)}")

    @classmethod
    def load(cls, filepath: str) -> 'TextClassifier':
        """
        Load a trained model from disk.

        Args:
            filepath: Path to the saved model file

        Returns:
            Loaded TextClassifier instance

        Raises:
            FileNotFoundError: If the file does not exist
            OSError: If the file cannot be read
        """
        # Check file exists
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")

        # Load model using pickle
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
        except Exception as e:
            raise OSError(f"Failed to load model: {str(e)}")

        # Create new instance and restore state
        classifier = cls()
        classifier.pipeline = data['pipeline']
        classifier._is_trained = data['_is_trained']

        return classifier
