"""
XGBoost Gradient Boosting Classifier Wrapper

A simplified wrapper around XGBoost for binary and multi-class classification.
Provides a clean API for training, prediction, and model persistence.
"""

import numpy as np
import xgboost as xgb
from typing import Any, Dict, Optional, Union
from pathlib import Path
import json


class GradientBoostingClassifier:
    """
    A wrapper for XGBoost gradient boosting classifier.

    Supports binary and multi-class classification with a simplified API.
    Handles numpy arrays, pandas DataFrames, and lists as input.

    Example:
        >>> classifier = GradientBoostingClassifier()
        >>> X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        >>> y_train = [0, 1, 0, 1]
        >>> metrics = classifier.train(X_train, y_train)
        >>> predictions = classifier.predict([[2, 3]])
        >>> probabilities = classifier.predict_proba([[2, 3]])
    """

    def __init__(self, **xgb_params):
        """
        Initialize the gradient boosting classifier.

        Args:
            **xgb_params: Optional XGBoost parameters (e.g., n_estimators, max_depth,
                         learning_rate, etc.). If not specified, XGBoost defaults are used.
        """
        self._model: Optional[xgb.Booster] = None
        self._n_features: Optional[int] = None
        self._classes: Optional[np.ndarray] = None
        self._xgb_params = xgb_params.copy() if xgb_params else {}

        # Set default parameters for classification
        if 'objective' not in self._xgb_params:
            self._xgb_params['objective'] = 'multi:softprob'
        if 'eval_metric' not in self._xgb_params:
            self._xgb_params['eval_metric'] = 'mlogloss'

    def _convert_to_numpy(self, X: Any, y: Optional[Any] = None) -> tuple:
        """
        Convert input data to numpy arrays.

        Args:
            X: Features (array-like)
            y: Labels (array-like, optional)

        Returns:
            Tuple of (X_array, y_array) or just X_array if y is None
        """
        # Convert X
        X_array = np.asarray(X)

        if y is None:
            return X_array

        # Convert y
        y_array = np.asarray(y)
        return X_array, y_array

    def _validate_training_inputs(self, X: np.ndarray, y: np.ndarray) -> None:
        """
        Validate inputs for training.

        Args:
            X: Feature array
            y: Label array

        Raises:
            ValueError: If inputs are invalid
        """
        # Check for empty
        if len(X) == 0:
            raise ValueError("X cannot be empty")
        if len(y) == 0:
            raise ValueError("y cannot be empty")

        # Check dimensions
        if X.ndim != 2:
            raise ValueError(f"X must be 2-dimensional, got shape {X.shape}")
        if y.ndim != 1:
            raise ValueError(f"y must be 1-dimensional, got shape {y.shape}")

        # Check matching samples
        if X.shape[0] != y.shape[0]:
            raise ValueError(
                f"X and y must have the same number of samples. "
                f"X has {X.shape[0]}, y has {y.shape[0]}"
            )

        # Check number of classes
        unique_classes = np.unique(y)
        if len(unique_classes) < 2:
            raise ValueError(
                f"y must contain at least 2 unique classes, got {len(unique_classes)}"
            )

        # Check for numeric data in X
        try:
            X.astype(float)
        except (ValueError, TypeError):
            raise ValueError("X must contain only numeric values")

    def _validate_prediction_inputs(self, X: np.ndarray) -> None:
        """
        Validate inputs for prediction.

        Args:
            X: Feature array

        Raises:
            RuntimeError: If model not trained
            ValueError: If inputs are invalid
        """
        # Check if model is trained
        if self._model is None:
            raise RuntimeError(
                "Model has not been trained yet. Call train() before predict()"
            )

        # Check for empty
        if len(X) == 0:
            raise ValueError("X cannot be empty")

        # Check dimensions
        if X.ndim != 2:
            raise ValueError(f"X must be 2-dimensional, got shape {X.shape}")

        # Check feature count matches
        if X.shape[1] != self._n_features:
            raise ValueError(
                f"X has {X.shape[1]} features, but model was trained with "
                f"{self._n_features} features"
            )

    def train(self, X: Any, y: Any, **kwargs) -> Dict[str, Any]:
        """
        Train the classifier on the provided data.

        Args:
            X: Training features (2D array-like: numpy array, pandas DataFrame, or list)
            y: Training labels (1D array-like: numpy array, pandas Series, or list)
            **kwargs: Additional parameters to pass to XGBoost training

        Returns:
            Dictionary containing training metrics:
                - n_samples: Number of training samples
                - n_features: Number of features
                - n_classes: Number of unique classes
                - train_accuracy: Training accuracy (0.0 to 1.0)

        Raises:
            ValueError: If inputs are invalid
        """
        # Check for None before conversion
        if X is None:
            raise ValueError("X cannot be None")
        if y is None:
            raise ValueError("y cannot be None")

        # Convert inputs to numpy arrays
        X_array, y_array = self._convert_to_numpy(X, y)

        # Validate inputs
        self._validate_training_inputs(X_array, y_array)

        # Extract and store classes
        self._classes = np.unique(y_array)
        n_classes = len(self._classes)

        # Store number of features
        self._n_features = X_array.shape[1]

        # Create class mapping (original labels -> 0, 1, 2, ...)
        class_to_idx = {label: idx for idx, label in enumerate(self._classes)}
        y_mapped = np.array([class_to_idx[label] for label in y_array])

        # Update XGBoost parameters with number of classes
        params = self._xgb_params.copy()
        params['num_class'] = n_classes

        # Create DMatrix
        dtrain = xgb.DMatrix(X_array, label=y_mapped)

        # Set default number of boosting rounds if not specified
        num_boost_round = kwargs.pop('num_boost_round', 100)

        # Train the model
        self._model = xgb.train(
            params,
            dtrain,
            num_boost_round=num_boost_round,
            **kwargs
        )

        # Calculate training accuracy
        train_predictions = self.predict(X_array)
        train_accuracy = np.mean(train_predictions == y_array)

        # Return metrics
        return {
            'n_samples': X_array.shape[0],
            'n_features': self._n_features,
            'n_classes': n_classes,
            'train_accuracy': float(train_accuracy)
        }

    def predict(self, X: Any) -> np.ndarray:
        """
        Predict class labels for samples.

        Args:
            X: Features (2D array-like)

        Returns:
            1D numpy array of predicted class labels

        Raises:
            RuntimeError: If model has not been trained yet
            ValueError: If input is invalid
        """
        # Check for None before conversion
        if X is None:
            raise ValueError("X cannot be None")

        # Convert to numpy array
        X_array = self._convert_to_numpy(X)

        # Validate inputs
        self._validate_prediction_inputs(X_array)

        # Create DMatrix
        dtest = xgb.DMatrix(X_array)

        # Get probability predictions
        proba = self._model.predict(dtest)

        # Convert probabilities to class indices
        predicted_indices = np.argmax(proba, axis=1)

        # Map back to original class labels
        predicted_classes = self._classes[predicted_indices]

        return predicted_classes

    def predict_proba(self, X: Any) -> np.ndarray:
        """
        Predict class probabilities for samples.

        Args:
            X: Features (2D array-like)

        Returns:
            2D numpy array of shape (n_samples, n_classes) containing probabilities.
            Each row sums to 1.0.

        Raises:
            RuntimeError: If model has not been trained yet
            ValueError: If input is invalid
        """
        # Check for None before conversion
        if X is None:
            raise ValueError("X cannot be None")

        # Convert to numpy array
        X_array = self._convert_to_numpy(X)

        # Validate inputs
        self._validate_prediction_inputs(X_array)

        # Create DMatrix
        dtest = xgb.DMatrix(X_array)

        # Get probability predictions
        proba = self._model.predict(dtest)

        return proba

    def save(self, filepath: str) -> None:
        """
        Save the trained model to a file.

        Args:
            filepath: Path where the model should be saved

        Raises:
            RuntimeError: If model has not been trained yet
            ValueError: If filepath is invalid
        """
        # Check if model is trained
        if self._model is None:
            raise RuntimeError(
                "Model has not been trained yet. Call train() before saving"
            )

        # Validate filepath
        if not filepath:
            raise ValueError("filepath cannot be empty")

        # Convert to Path object
        path = Path(filepath)

        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)

        # Save the XGBoost model
        self._model.save_model(str(path))

        # Save metadata (classes and n_features) in a separate JSON file
        metadata_path = path.parent / f"{path.stem}_metadata.json"
        metadata = {
            'n_features': self._n_features,
            'classes': self._classes.tolist(),
            'xgb_params': self._xgb_params
        }

        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)

    @classmethod
    def load(cls, filepath: str) -> 'GradientBoostingClassifier':
        """
        Load a trained model from a file.

        Args:
            filepath: Path to the saved model file

        Returns:
            A new GradientBoostingClassifier instance with the loaded model

        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If filepath is invalid
        """
        # Validate filepath
        if not filepath:
            raise ValueError("filepath cannot be empty")

        # Convert to Path object
        path = Path(filepath)

        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        # Load metadata
        metadata_path = path.parent / f"{path.stem}_metadata.json"
        if not metadata_path.exists():
            raise FileNotFoundError(f"Metadata file not found: {metadata_path}")

        with open(metadata_path, 'r') as f:
            metadata = json.load(f)

        # Create new instance
        instance = cls(**metadata.get('xgb_params', {}))

        # Load the XGBoost model
        booster = xgb.Booster()
        booster.load_model(str(path))
        instance._model = booster

        # Restore metadata
        instance._n_features = metadata['n_features']
        instance._classes = np.array(metadata['classes'])

        return instance
