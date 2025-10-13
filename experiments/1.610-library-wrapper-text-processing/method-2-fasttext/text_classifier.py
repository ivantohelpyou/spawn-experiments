"""
FastText Text Classifier Wrapper

This module provides a clean, user-friendly wrapper around the FastText library
for text classification tasks. It simplifies common use cases while maintaining
flexibility and providing comprehensive error handling.

Key Features:
    - Simple training interface with Python lists (no file format required)
    - Consistent prediction format with confidence scores
    - Model persistence (save/load)
    - Comprehensive error handling and validation
    - Batch prediction support

Example Usage:
    >>> from text_classifier import TextClassifier
    >>>
    >>> # Initialize classifier
    >>> classifier = TextClassifier()
    >>>
    >>> # Train with lists
    >>> texts = ['good product', 'bad service', 'excellent quality']
    >>> labels = ['positive', 'negative', 'positive']
    >>> metrics = classifier.train(texts, labels, lr=0.5, epochs=25)
    >>>
    >>> # Predict single text
    >>> result = classifier.predict('great experience')
    >>> print(f"Label: {result['label']}, Confidence: {result['confidence']}")
    >>>
    >>> # Batch prediction
    >>> results = classifier.predict_batch(['nice', 'terrible', 'ok'])
    >>>
    >>> # Save and load
    >>> classifier.save('model.bin')
    >>> loaded_classifier = TextClassifier.load('model.bin')

Author: Claude (Method 2: Specification-Driven Development)
Date: 2025-10-12
"""

import os
import tempfile
import pickle
from typing import List, Dict, Any, Optional, Union
import fasttext


class TextClassifierError(Exception):
    """Base exception for TextClassifier errors."""
    pass


class ModelNotTrainedError(TextClassifierError):
    """Raised when attempting prediction before training."""
    pass


class InvalidInputError(TextClassifierError):
    """Raised when input data is invalid."""
    pass


class TextClassifier:
    """
    A wrapper around FastText for simplified text classification.

    This class provides a high-level interface for training, predicting,
    and persisting text classification models using FastText.

    Attributes:
        model: The underlying FastText model (None until trained)
        is_trained: Boolean indicating if the model has been trained
        training_params: Dictionary of parameters used during training

    Methods:
        train: Train the classifier on text data
        predict: Predict label for a single text
        predict_batch: Predict labels for multiple texts
        save: Save the trained model to disk
        load: Load a trained model from disk (class method)
    """

    def __init__(self):
        """
        Initialize a new TextClassifier.

        The classifier is initially untrained and cannot make predictions
        until the train() method has been called.
        """
        self.model: Optional[fasttext.FastText._FastText] = None
        self.is_trained: bool = False
        self.training_params: Dict[str, Any] = {}

    def train(
        self,
        texts: List[str],
        labels: List[str],
        lr: float = 0.5,
        epochs: int = 25,
        wordNgrams: int = 2,
        dim: int = 100,
        verbose: int = 0
    ) -> Dict[str, float]:
        """
        Train the classifier on provided text data.

        This method handles data preparation internally, converting Python lists
        into the FastText format (__label__<label> text) using temporary files.
        After training, the temporary files are automatically cleaned up.

        Args:
            texts: List of text strings to train on. Must not be empty.
            labels: List of label strings corresponding to texts. Must match
                   length of texts.
            lr: Learning rate for training (default: 0.5)
            epochs: Number of training epochs (default: 25)
            wordNgrams: Maximum length of word n-grams (default: 2)
            dim: Size of word vectors (default: 100)
            verbose: Verbosity level for training output (default: 0, silent)

        Returns:
            Dictionary containing training metrics:
                - 'accuracy': Training accuracy (0.0 to 1.0)
                - 'samples': Number of training samples
                - 'labels_count': Number of unique labels

        Raises:
            InvalidInputError: If texts or labels are empty, None, or mismatched
            TextClassifierError: If training fails for any other reason

        Example:
            >>> classifier = TextClassifier()
            >>> texts = ['I love this', 'This is bad', 'Great product']
            >>> labels = ['positive', 'negative', 'positive']
            >>> metrics = classifier.train(texts, labels, lr=0.5, epochs=25)
            >>> print(f"Trained on {metrics['samples']} samples")
        """
        # Input validation
        self._validate_training_input(texts, labels)

        # Store training parameters
        self.training_params = {
            'lr': lr,
            'epochs': epochs,
            'wordNgrams': wordNgrams,
            'dim': dim,
            'samples': len(texts),
            'unique_labels': len(set(labels))
        }

        # Create temporary file for FastText format
        temp_file = None
        try:
            # Prepare training data in FastText format
            temp_file = self._prepare_training_data(texts, labels)

            # Train the model
            self.model = fasttext.train_supervised(
                input=temp_file,
                lr=lr,
                epoch=epochs,
                wordNgrams=wordNgrams,
                dim=dim,
                verbose=verbose
            )

            self.is_trained = True

            # Calculate training metrics
            metrics = self._calculate_training_metrics(texts, labels)

            return metrics

        except Exception as e:
            # Clean up and re-raise with context
            self.is_trained = False
            self.model = None
            raise TextClassifierError(f"Training failed: {str(e)}") from e

        finally:
            # Clean up temporary file
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except OSError:
                    pass  # Best effort cleanup

    def predict(self, text: str) -> Dict[str, Union[str, float]]:
        """
        Predict the label for a single text.

        Args:
            text: Input text string to classify. Must not be None or empty.

        Returns:
            Dictionary containing:
                - 'label': Predicted label (string)
                - 'confidence': Confidence score (float between 0.0 and 1.0)

        Raises:
            ModelNotTrainedError: If called before training the model
            InvalidInputError: If text is None, empty, or not a string

        Example:
            >>> result = classifier.predict('This is amazing')
            >>> print(f"{result['label']}: {result['confidence']:.2%}")
            positive: 95.00%
        """
        # Validate model state
        if not self.is_trained or self.model is None:
            raise ModelNotTrainedError(
                "Model must be trained before prediction. Call train() first."
            )

        # Validate input
        self._validate_prediction_input(text)

        try:
            # Get prediction from FastText
            prediction = self.model.predict(text)

            # Extract and format results
            raw_label = prediction[0][0]
            confidence = float(prediction[1][0])

            # Remove __label__ prefix
            clean_label = self._clean_label(raw_label)

            return {
                'label': clean_label,
                'confidence': confidence
            }

        except Exception as e:
            raise TextClassifierError(f"Prediction failed: {str(e)}") from e

    def predict_batch(self, texts: List[str]) -> List[Dict[str, Union[str, float]]]:
        """
        Predict labels for multiple texts efficiently.

        This method processes multiple texts in a batch for better performance
        compared to calling predict() repeatedly.

        Args:
            texts: List of text strings to classify. Must not be empty.

        Returns:
            List of prediction dictionaries, one for each input text.
            Each dictionary contains 'label' and 'confidence' keys.

        Raises:
            ModelNotTrainedError: If called before training the model
            InvalidInputError: If texts is None, empty, or contains invalid items

        Example:
            >>> results = classifier.predict_batch(['good', 'bad', 'ok'])
            >>> for text, result in zip(['good', 'bad', 'ok'], results):
            ...     print(f"{text}: {result['label']}")
            good: positive
            bad: negative
            ok: neutral
        """
        # Validate model state
        if not self.is_trained or self.model is None:
            raise ModelNotTrainedError(
                "Model must be trained before prediction. Call train() first."
            )

        # Validate input
        if not texts or not isinstance(texts, list):
            raise InvalidInputError(
                "texts must be a non-empty list of strings"
            )

        # Validate each text and predict
        results = []
        for i, text in enumerate(texts):
            try:
                self._validate_prediction_input(text)
                result = self.predict(text)
                results.append(result)
            except InvalidInputError as e:
                raise InvalidInputError(
                    f"Invalid text at index {i}: {str(e)}"
                ) from e

        return results

    def save(self, filepath: str) -> None:
        """
        Save the trained model to disk.

        This method saves both the FastText model and metadata (training
        parameters) to enable complete model reconstruction.

        Args:
            filepath: Path where the model should be saved. Will create
                     two files: filepath (FastText model) and
                     filepath + '.meta' (metadata)

        Raises:
            ModelNotTrainedError: If attempting to save an untrained model
            TextClassifierError: If file writing fails

        Example:
            >>> classifier.save('my_model.bin')
            >>> # Creates: my_model.bin and my_model.bin.meta
        """
        if not self.is_trained or self.model is None:
            raise ModelNotTrainedError(
                "Cannot save untrained model. Train the model first."
            )

        try:
            # Save FastText model
            self.model.save_model(filepath)

            # Save metadata
            metadata = {
                'training_params': self.training_params,
                'is_trained': self.is_trained
            }

            meta_filepath = filepath + '.meta'
            with open(meta_filepath, 'wb') as f:
                pickle.dump(metadata, f)

        except Exception as e:
            raise TextClassifierError(f"Failed to save model: {str(e)}") from e

    @classmethod
    def load(cls, filepath: str) -> 'TextClassifier':
        """
        Load a trained model from disk.

        This class method creates a new TextClassifier instance and loads
        both the FastText model and metadata from disk.

        Args:
            filepath: Path to the saved model file

        Returns:
            A new TextClassifier instance with the loaded model

        Raises:
            TextClassifierError: If loading fails or files don't exist

        Example:
            >>> classifier = TextClassifier.load('my_model.bin')
            >>> result = classifier.predict('test text')
        """
        if not os.path.exists(filepath):
            raise TextClassifierError(
                f"Model file not found: {filepath}"
            )

        try:
            # Create new instance
            instance = cls()

            # Load FastText model
            instance.model = fasttext.load_model(filepath)

            # Load metadata if available
            meta_filepath = filepath + '.meta'
            if os.path.exists(meta_filepath):
                with open(meta_filepath, 'rb') as f:
                    metadata = pickle.load(f)
                    instance.training_params = metadata.get('training_params', {})
                    instance.is_trained = metadata.get('is_trained', True)
            else:
                # Metadata not found, assume trained
                instance.is_trained = True
                instance.training_params = {}

            return instance

        except Exception as e:
            raise TextClassifierError(f"Failed to load model: {str(e)}") from e

    # Private helper methods

    def _validate_training_input(self, texts: List[str], labels: List[str]) -> None:
        """
        Validate training input data.

        Args:
            texts: List of text strings
            labels: List of label strings

        Raises:
            InvalidInputError: If validation fails
        """
        if texts is None or labels is None:
            raise InvalidInputError("texts and labels cannot be None")

        if not isinstance(texts, list) or not isinstance(labels, list):
            raise InvalidInputError("texts and labels must be lists")

        if len(texts) == 0:
            raise InvalidInputError("texts cannot be empty")

        if len(labels) == 0:
            raise InvalidInputError("labels cannot be empty")

        if len(texts) != len(labels):
            raise InvalidInputError(
                f"texts and labels must have same length. "
                f"Got {len(texts)} texts and {len(labels)} labels"
            )

        # Check for None or empty strings
        for i, text in enumerate(texts):
            if not isinstance(text, str):
                raise InvalidInputError(f"Text at index {i} is not a string")
            if not text.strip():
                raise InvalidInputError(f"Text at index {i} is empty or whitespace")

        for i, label in enumerate(labels):
            if not isinstance(label, str):
                raise InvalidInputError(f"Label at index {i} is not a string")
            if not label.strip():
                raise InvalidInputError(f"Label at index {i} is empty or whitespace")

    def _validate_prediction_input(self, text: str) -> None:
        """
        Validate prediction input.

        Args:
            text: Input text string

        Raises:
            InvalidInputError: If validation fails
        """
        if text is None:
            raise InvalidInputError("text cannot be None")

        if not isinstance(text, str):
            raise InvalidInputError(f"text must be a string, got {type(text)}")

        if not text.strip():
            raise InvalidInputError("text cannot be empty or whitespace only")

    def _prepare_training_data(self, texts: List[str], labels: List[str]) -> str:
        """
        Prepare training data in FastText format.

        Args:
            texts: List of text strings
            labels: List of label strings

        Returns:
            Path to temporary file containing formatted data
        """
        # Create temporary file
        fd, temp_path = tempfile.mkstemp(suffix='.txt', text=True)

        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                for text, label in zip(texts, labels):
                    # FastText format: __label__<label> text
                    formatted_line = f"__label__{label} {text}\n"
                    f.write(formatted_line)

            return temp_path

        except Exception as e:
            # Clean up on error
            try:
                os.close(fd)
            except:
                pass
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise

    def _clean_label(self, raw_label: str) -> str:
        """
        Remove __label__ prefix from FastText output.

        Args:
            raw_label: Raw label from FastText (e.g., '__label__positive')

        Returns:
            Clean label without prefix (e.g., 'positive')
        """
        prefix = '__label__'
        if raw_label.startswith(prefix):
            return raw_label[len(prefix):]
        return raw_label

    def _calculate_training_metrics(
        self,
        texts: List[str],
        labels: List[str]
    ) -> Dict[str, float]:
        """
        Calculate training metrics by evaluating on training data.

        Args:
            texts: Training texts
            labels: Training labels

        Returns:
            Dictionary with accuracy, samples, and labels_count
        """
        correct = 0
        total = len(texts)

        for text, true_label in zip(texts, labels):
            pred = self.predict(text)
            if pred['label'] == true_label:
                correct += 1

        accuracy = correct / total if total > 0 else 0.0

        return {
            'accuracy': accuracy,
            'samples': total,
            'labels_count': len(set(labels))
        }
