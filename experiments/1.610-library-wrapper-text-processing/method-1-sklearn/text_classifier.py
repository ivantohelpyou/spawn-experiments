"""
scikit-learn Text Classifier Wrapper
Method 1: Immediate Implementation
Wrapper around sklearn pipeline for text classification
"""

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import pickle


class TextClassifier:
    """Wrapper for sklearn text classification pipeline"""

    def __init__(self):
        self.pipeline = Pipeline([
            ('vectorizer', CountVectorizer()),
            ('classifier', MultinomialNB())
        ])
        self._is_trained = False

    def train(self, texts, labels, **params):
        """Train the classifier

        Args:
            texts: List of text strings
            labels: List of label strings
            **params: Unused for now

        Returns:
            dict with training metrics
        """
        # Train the pipeline
        self.pipeline.fit(texts, labels)
        self._is_trained = True

        # Calculate training accuracy
        predictions = self.pipeline.predict(texts)
        correct = sum(p == l for p, l in zip(predictions, labels))
        accuracy = correct / len(labels)

        return {'accuracy': accuracy}

    def predict(self, text):
        """Predict label for single text

        Args:
            text: Text string to classify

        Returns:
            dict with label and confidence
        """
        if not self._is_trained:
            raise ValueError("Model not trained yet")

        # Get prediction and probabilities
        label = self.pipeline.predict([text])[0]
        proba = self.pipeline.predict_proba([text])[0]
        confidence = float(max(proba))

        return {'label': label, 'confidence': confidence}

    def predict_batch(self, texts):
        """Predict labels for multiple texts

        Args:
            texts: List of text strings

        Returns:
            List of dicts with label and confidence
        """
        if not self._is_trained:
            raise ValueError("Model not trained yet")

        labels = self.pipeline.predict(texts)
        probas = self.pipeline.predict_proba(texts)

        results = []
        for label, proba in zip(labels, probas):
            results.append({
                'label': label,
                'confidence': float(max(proba))
            })

        return results

    def save(self, path):
        """Save model to disk"""
        if not self._is_trained:
            raise ValueError("Model not trained yet")

        with open(path, 'wb') as f:
            pickle.dump(self.pipeline, f)

    @classmethod
    def load(cls, path):
        """Load model from disk"""
        classifier = cls()

        with open(path, 'rb') as f:
            classifier.pipeline = pickle.load(f)

        classifier._is_trained = True
        return classifier
