"""
Text Classification Wrapper for scikit-learn

This module provides a clean, user-friendly interface for text classification using
scikit-learn's Pipeline with CountVectorizer and MultinomialNB. It simplifies common
use cases while providing robust error handling and comprehensive documentation.

Key Features:
    - Simple training interface with Python lists (no file format requirements)
    - Consistent prediction output format with confidence scores
    - Model persistence (save/load functionality)
    - Comprehensive error handling and validation
    - Single and batch prediction support
    - Training metrics and diagnostics

Example Usage:
    >>> from text_classifier import TextClassifier
    >>>
    >>> # Initialize classifier
    >>> classifier = TextClassifier()
    >>>
    >>> # Train with lists of texts and labels
    >>> texts = ['I love this', 'This is terrible', 'Great quality']
    >>> labels = ['positive', 'negative', 'positive']
    >>> metrics = classifier.train(texts, labels)
    >>> print(f"Training accuracy: {metrics['accuracy']:.2f}")
    >>>
    >>> # Predict single text
    >>> result = classifier.predict('Amazing product!')
    >>> print(f"{result['label']} (confidence: {result['confidence']:.2f})")
    >>>
    >>> # Predict batch
    >>> results = classifier.predict_batch(['good', 'bad', 'okay'])
    >>>
    >>> # Save and load model
    >>> classifier.save('model.pkl')
    >>> loaded_classifier = TextClassifier.load('model.pkl')

Author: Claude (Method 2 - Specification-Driven Development)
Date: 2025-10-12
"""

import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import warnings

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


class TextClassificationError(Exception):
    """
    Base exception class for text classification errors.

    This exception is raised when errors specific to the text classification
    process occur, allowing for more precise error handling.
    """
    pass


class ModelNotTrainedError(TextClassificationError):
    """
    Exception raised when attempting to use an untrained model.

    This error occurs when prediction methods are called before the model
    has been trained with training data.
    """
    pass


class InvalidInputError(TextClassificationError):
    """
    Exception raised when input data is invalid or malformed.

    This error occurs when input texts, labels, or parameters do not meet
    the expected format or requirements.
    """
    pass


class TextClassifier:
    """
    A scikit-learn based text classifier with a simplified interface.

    This class wraps scikit-learn's Pipeline combining CountVectorizer for
    text vectorization and MultinomialNB for classification. It provides
    a clean API for training, prediction, and model persistence.

    Attributes:
        _pipeline (Pipeline): The scikit-learn pipeline (vectorizer + classifier)
        _is_trained (bool): Flag indicating whether the model has been trained
        _classes (List[str]): List of class labels learned during training
        _training_config (Dict[str, Any]): Configuration used during training

    Args:
        vectorizer_params (Dict[str, Any], optional): Parameters for CountVectorizer.
            Common parameters include:
                - max_features: Maximum number of features (vocabulary size)
                - ngram_range: Tuple of (min_n, max_n) for n-gram extraction
                - min_df: Minimum document frequency for terms
                - max_df: Maximum document frequency for terms
        classifier_params (Dict[str, Any], optional): Parameters for MultinomialNB.
            Common parameters include:
                - alpha: Additive (Laplace/Lidstone) smoothing parameter
                - fit_prior: Whether to learn class prior probabilities

    Examples:
        >>> # Basic usage
        >>> clf = TextClassifier()
        >>> clf.train(['text1', 'text2'], ['label1', 'label2'])
        >>> result = clf.predict('new text')

        >>> # Custom parameters
        >>> clf = TextClassifier(
        ...     vectorizer_params={'max_features': 5000, 'ngram_range': (1, 2)},
        ...     classifier_params={'alpha': 0.5}
        ... )
    """

    def __init__(
        self,
        vectorizer_params: Optional[Dict[str, Any]] = None,
        classifier_params: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the TextClassifier with optional custom parameters.

        Args:
            vectorizer_params: Optional parameters for CountVectorizer
            classifier_params: Optional parameters for MultinomialNB
        """
        # Set default parameters if not provided
        vec_params = vectorizer_params if vectorizer_params is not None else {}
        clf_params = classifier_params if classifier_params is not None else {}

        # Create the pipeline
        self._pipeline = Pipeline([
            ('vectorizer', CountVectorizer(**vec_params)),
            ('classifier', MultinomialNB(**clf_params))
        ])

        # Initialize state tracking
        self._is_trained = False
        self._classes = []
        self._training_config = {
            'vectorizer_params': vec_params,
            'classifier_params': clf_params
        }

    def train(
        self,
        texts: List[str],
        labels: List[str],
        return_metrics: bool = True
    ) -> Dict[str, Any]:
        """
        Train the text classifier on provided texts and labels.

        This method trains the internal pipeline (CountVectorizer + MultinomialNB)
        on the provided training data. It performs comprehensive validation of
        input data and returns training metrics.

        Args:
            texts: List of text strings to train on. Must not be empty.
            labels: List of label strings corresponding to texts. Must be same
                length as texts.
            return_metrics: If True, calculate and return training metrics.
                Default is True.

        Returns:
            Dictionary containing training metrics:
                - 'accuracy': Training accuracy (float, 0-1)
                - 'num_samples': Number of training samples (int)
                - 'num_classes': Number of unique classes (int)
                - 'classes': List of class labels (List[str])

        Raises:
            InvalidInputError: If texts or labels are invalid:
                - Either list is empty
                - Lists have different lengths
                - Any text is None or empty string
                - Any label is None or empty string
                - Less than 2 unique classes

        Examples:
            >>> clf = TextClassifier()
            >>> texts = ['I love this', 'I hate this', 'This is great']
            >>> labels = ['positive', 'negative', 'positive']
            >>> metrics = clf.train(texts, labels)
            >>> print(f"Accuracy: {metrics['accuracy']:.2f}")
            Accuracy: 1.00
        """
        # Validate input types
        if not isinstance(texts, list):
            raise InvalidInputError(
                f"texts must be a list, got {type(texts).__name__}"
            )
        if not isinstance(labels, list):
            raise InvalidInputError(
                f"labels must be a list, got {type(labels).__name__}"
            )

        # Validate non-empty inputs
        if len(texts) == 0:
            raise InvalidInputError("texts list cannot be empty")
        if len(labels) == 0:
            raise InvalidInputError("labels list cannot be empty")

        # Validate matching lengths
        if len(texts) != len(labels):
            raise InvalidInputError(
                f"texts and labels must have same length. "
                f"Got texts={len(texts)}, labels={len(labels)}"
            )

        # Validate individual texts
        for idx, text in enumerate(texts):
            if text is None:
                raise InvalidInputError(
                    f"Text at index {idx} is None. All texts must be valid strings."
                )
            if not isinstance(text, str):
                raise InvalidInputError(
                    f"Text at index {idx} is not a string. Got {type(text).__name__}."
                )
            if len(text.strip()) == 0:
                raise InvalidInputError(
                    f"Text at index {idx} is empty or whitespace only. "
                    "All texts must contain content."
                )

        # Validate individual labels
        for idx, label in enumerate(labels):
            if label is None:
                raise InvalidInputError(
                    f"Label at index {idx} is None. All labels must be valid strings."
                )
            if not isinstance(label, str):
                raise InvalidInputError(
                    f"Label at index {idx} is not a string. Got {type(label).__name__}."
                )
            if len(label.strip()) == 0:
                raise InvalidInputError(
                    f"Label at index {idx} is empty or whitespace only. "
                    "All labels must contain content."
                )

        # Validate sufficient classes
        unique_labels = set(labels)
        if len(unique_labels) < 2:
            raise InvalidInputError(
                f"Training requires at least 2 unique classes. "
                f"Got {len(unique_labels)}: {unique_labels}"
            )

        # Train the pipeline
        try:
            self._pipeline.fit(texts, labels)
            self._is_trained = True
            self._classes = sorted(unique_labels)
        except Exception as e:
            # Wrap any scikit-learn errors with context
            raise TextClassificationError(
                f"Error during model training: {str(e)}"
            ) from e

        # Calculate and return metrics if requested
        if return_metrics:
            try:
                accuracy = self._pipeline.score(texts, labels)
                metrics = {
                    'accuracy': float(accuracy),
                    'num_samples': len(texts),
                    'num_classes': len(unique_labels),
                    'classes': self._classes
                }
                return metrics
            except Exception as e:
                # If metrics calculation fails, return basic info
                warnings.warn(
                    f"Could not calculate training metrics: {str(e)}",
                    RuntimeWarning
                )
                return {
                    'accuracy': None,
                    'num_samples': len(texts),
                    'num_classes': len(unique_labels),
                    'classes': self._classes
                }

        # Return basic info if metrics not requested
        return {
            'num_samples': len(texts),
            'num_classes': len(unique_labels),
            'classes': self._classes
        }

    def predict(self, text: str) -> Dict[str, Union[str, float]]:
        """
        Predict the class label for a single text string.

        This method returns the predicted class label along with a confidence
        score (probability) for the prediction. The model must be trained
        before calling this method.

        Args:
            text: The text string to classify. Must not be None or empty.

        Returns:
            Dictionary containing prediction results:
                - 'label': Predicted class label (str)
                - 'confidence': Confidence score for prediction (float, 0-1)

        Raises:
            ModelNotTrainedError: If predict is called before training the model
            InvalidInputError: If text is None, not a string, or empty

        Examples:
            >>> clf = TextClassifier()
            >>> clf.train(['good', 'bad'], ['pos', 'neg'])
            >>> result = clf.predict('excellent')
            >>> print(f"{result['label']}: {result['confidence']:.2f}")
            pos: 0.95
        """
        # Check if model is trained
        if not self._is_trained:
            raise ModelNotTrainedError(
                "Model has not been trained yet. Call train() before predict()."
            )

        # Validate input
        if text is None:
            raise InvalidInputError("text cannot be None")
        if not isinstance(text, str):
            raise InvalidInputError(
                f"text must be a string, got {type(text).__name__}"
            )
        if len(text.strip()) == 0:
            raise InvalidInputError(
                "text cannot be empty or whitespace only"
            )

        # Perform prediction
        try:
            # sklearn's pipeline.predict expects a list
            text_list = [text]

            # Get prediction
            predicted_label = self._pipeline.predict(text_list)[0]

            # Get confidence scores
            probabilities = self._pipeline.predict_proba(text_list)[0]

            # Find the confidence for the predicted label
            label_index = list(self._pipeline.classes_).index(predicted_label)
            confidence = float(probabilities[label_index])

            return {
                'label': predicted_label,
                'confidence': confidence
            }

        except Exception as e:
            raise TextClassificationError(
                f"Error during prediction: {str(e)}"
            ) from e

    def predict_batch(self, texts: List[str]) -> List[Dict[str, Union[str, float]]]:
        """
        Predict class labels for multiple text strings efficiently.

        This method performs batch prediction, which is more efficient than
        calling predict() multiple times. Returns a list of prediction
        dictionaries in the same order as the input texts.

        Args:
            texts: List of text strings to classify. Must not be empty.
                Each text must be a valid non-empty string.

        Returns:
            List of dictionaries, one per input text, each containing:
                - 'label': Predicted class label (str)
                - 'confidence': Confidence score for prediction (float, 0-1)

        Raises:
            ModelNotTrainedError: If predict_batch is called before training
            InvalidInputError: If texts list is invalid or contains invalid texts

        Examples:
            >>> clf = TextClassifier()
            >>> clf.train(['good', 'bad'], ['pos', 'neg'])
            >>> results = clf.predict_batch(['great', 'terrible', 'okay'])
            >>> for text, result in zip(['great', 'terrible', 'okay'], results):
            ...     print(f"{text}: {result['label']}")
            great: pos
            terrible: neg
            okay: pos
        """
        # Check if model is trained
        if not self._is_trained:
            raise ModelNotTrainedError(
                "Model has not been trained yet. Call train() before predict_batch()."
            )

        # Validate input type
        if not isinstance(texts, list):
            raise InvalidInputError(
                f"texts must be a list, got {type(texts).__name__}"
            )

        # Validate non-empty
        if len(texts) == 0:
            raise InvalidInputError("texts list cannot be empty")

        # Validate individual texts
        for idx, text in enumerate(texts):
            if text is None:
                raise InvalidInputError(
                    f"Text at index {idx} is None. All texts must be valid strings."
                )
            if not isinstance(text, str):
                raise InvalidInputError(
                    f"Text at index {idx} is not a string. Got {type(text).__name__}."
                )
            if len(text.strip()) == 0:
                raise InvalidInputError(
                    f"Text at index {idx} is empty or whitespace only. "
                    "All texts must contain content."
                )

        # Perform batch prediction
        try:
            # Get predictions
            predicted_labels = self._pipeline.predict(texts)

            # Get confidence scores
            probabilities = self._pipeline.predict_proba(texts)

            # Build result list
            results = []
            for label, probs in zip(predicted_labels, probabilities):
                # Find the confidence for the predicted label
                label_index = list(self._pipeline.classes_).index(label)
                confidence = float(probs[label_index])

                results.append({
                    'label': label,
                    'confidence': confidence
                })

            return results

        except Exception as e:
            raise TextClassificationError(
                f"Error during batch prediction: {str(e)}"
            ) from e

    def save(self, filepath: Union[str, Path]) -> None:
        """
        Save the trained model to disk using pickle.

        This method serializes the entire classifier state including the
        trained pipeline, configuration, and metadata. The model can be
        loaded later using the load() class method.

        Args:
            filepath: Path where the model should be saved. Can be a string
                or Path object. Parent directory must exist.

        Raises:
            ModelNotTrainedError: If attempting to save an untrained model
            TextClassificationError: If file I/O error occurs during save

        Examples:
            >>> clf = TextClassifier()
            >>> clf.train(['text1', 'text2'], ['label1', 'label2'])
            >>> clf.save('my_model.pkl')
            >>> clf.save('/path/to/model.pkl')

        Notes:
            - Creates or overwrites the file at the specified path
            - Uses pickle protocol 4 for compatibility
            - Saved file contains complete model state for reconstruction
        """
        # Check if model is trained
        if not self._is_trained:
            raise ModelNotTrainedError(
                "Cannot save an untrained model. Train the model first."
            )

        # Convert to Path object for easier handling
        filepath = Path(filepath)

        # Validate parent directory exists
        if not filepath.parent.exists():
            raise TextClassificationError(
                f"Parent directory does not exist: {filepath.parent}"
            )

        # Prepare model state
        model_state = {
            'pipeline': self._pipeline,
            'is_trained': self._is_trained,
            'classes': self._classes,
            'training_config': self._training_config,
            'version': '1.0'  # For future compatibility
        }

        # Save to disk
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(model_state, f, protocol=4)
        except Exception as e:
            raise TextClassificationError(
                f"Error saving model to {filepath}: {str(e)}"
            ) from e

    @classmethod
    def load(cls, filepath: Union[str, Path]) -> 'TextClassifier':
        """
        Load a trained model from disk.

        This class method creates a new TextClassifier instance and restores
        its state from a previously saved model file.

        Args:
            filepath: Path to the saved model file. Can be a string or Path object.

        Returns:
            TextClassifier instance with restored state from the saved model

        Raises:
            TextClassificationError: If file doesn't exist, is corrupted, or
                cannot be loaded for any reason

        Examples:
            >>> # Save a model
            >>> clf = TextClassifier()
            >>> clf.train(['text1', 'text2'], ['label1', 'label2'])
            >>> clf.save('model.pkl')
            >>>
            >>> # Load the model later
            >>> loaded_clf = TextClassifier.load('model.pkl')
            >>> result = loaded_clf.predict('new text')

        Notes:
            - Loaded model is ready for immediate use (no retraining needed)
            - All training configuration and state is preserved
            - Compatible with models saved by the save() method
        """
        # Convert to Path object
        filepath = Path(filepath)

        # Validate file exists
        if not filepath.exists():
            raise TextClassificationError(
                f"Model file does not exist: {filepath}"
            )

        # Load from disk
        try:
            with open(filepath, 'rb') as f:
                model_state = pickle.load(f)
        except Exception as e:
            raise TextClassificationError(
                f"Error loading model from {filepath}: {str(e)}"
            ) from e

        # Validate model state
        required_keys = {'pipeline', 'is_trained', 'classes', 'training_config'}
        if not all(key in model_state for key in required_keys):
            raise TextClassificationError(
                f"Invalid model file: missing required keys. "
                f"File may be corrupted or from incompatible version."
            )

        # Create new instance
        instance = cls()

        # Restore state
        instance._pipeline = model_state['pipeline']
        instance._is_trained = model_state['is_trained']
        instance._classes = model_state['classes']
        instance._training_config = model_state['training_config']

        return instance

    def is_trained(self) -> bool:
        """
        Check if the model has been trained.

        Returns:
            True if model has been trained, False otherwise

        Examples:
            >>> clf = TextClassifier()
            >>> clf.is_trained()
            False
            >>> clf.train(['text'], ['label'])
            >>> clf.is_trained()
            True
        """
        return self._is_trained

    def get_classes(self) -> List[str]:
        """
        Get the list of classes the model was trained on.

        Returns:
            Sorted list of class labels (empty if not trained)

        Raises:
            ModelNotTrainedError: If called before training the model

        Examples:
            >>> clf = TextClassifier()
            >>> clf.train(['a', 'b', 'c'], ['x', 'y', 'x'])
            >>> clf.get_classes()
            ['x', 'y']
        """
        if not self._is_trained:
            raise ModelNotTrainedError(
                "Model has not been trained yet. Call train() first."
            )
        return self._classes.copy()

    def __repr__(self) -> str:
        """
        Return string representation of the classifier.

        Returns:
            String describing the classifier state
        """
        if self._is_trained:
            return (
                f"TextClassifier(trained=True, "
                f"classes={len(self._classes)}, "
                f"labels={self._classes})"
            )
        else:
            return "TextClassifier(trained=False)"
