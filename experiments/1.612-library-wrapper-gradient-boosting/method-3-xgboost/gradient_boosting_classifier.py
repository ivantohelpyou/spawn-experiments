"""
XGBoost Gradient Boosting Classifier Wrapper.

Provides a simple, consistent API for gradient boosting classification
using XGBoost as the underlying implementation.
"""

import numpy as np
import pandas as pd
import xgboost as xgb
import os
from typing import Union, Dict, Any


class GradientBoostingClassifier:
    """
    A wrapper around XGBoost for gradient boosting classification.

    Provides a simplified API for training, prediction, and serialization
    with comprehensive input validation and error handling.
    """

    def __init__(self):
        """Initialize the classifier."""
        self.model_ = None
        self.n_features_ = None
        self.classes_ = None

    def train(self, X, y, **kwargs) -> Dict[str, Any]:
        """
        Train the gradient boosting classifier.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            Training data. Can be numpy array, pandas DataFrame, or list of lists.
        y : array-like of shape (n_samples,)
            Target labels. Can be numpy array, pandas Series, or list.
        **kwargs : dict
            Additional parameters to pass to XGBoost classifier.

        Returns
        -------
        dict
            Dictionary containing training metrics:
            - n_samples: Number of training samples
            - n_features: Number of features
            - n_classes: Number of unique classes
            - train_accuracy: Training accuracy score

        Raises
        ------
        ValueError
            If inputs are invalid (None, empty, wrong shape, insufficient classes, etc.)
        """
        # Validate inputs are not None
        if X is None:
            raise ValueError("X cannot be None")
        if y is None:
            raise ValueError("y cannot be None")

        # Convert to numpy arrays for validation
        X_array = self._convert_to_array(X)
        y_array = self._convert_to_array(y).ravel()

        # Validate not empty
        if len(X_array) == 0:
            raise ValueError("X cannot be empty")
        if len(y_array) == 0:
            raise ValueError("y cannot be empty")

        # Validate X is 2D
        if X_array.ndim != 2:
            raise ValueError("X must be 2-dimensional")

        # Validate shapes match
        if X_array.shape[0] != y_array.shape[0]:
            raise ValueError("X and y must have the same number of samples")

        # Validate no NaN or infinite values
        if np.any(np.isnan(X_array)):
            raise ValueError("X contains NaN values")
        if np.any(np.isinf(X_array)):
            raise ValueError("X contains infinite values")

        # Get unique classes
        unique_classes = np.unique(y_array)
        n_classes = len(unique_classes)

        # Validate at least 2 classes
        if n_classes < 2:
            raise ValueError("y must have at least 2 classes")

        # Store metadata
        self.n_features_ = X_array.shape[1]
        self.classes_ = unique_classes

        # Set up XGBoost parameters
        xgb_params = {
            'objective': 'multi:softprob' if n_classes > 2 else 'binary:logistic',
            'eval_metric': 'mlogloss' if n_classes > 2 else 'logloss',
            'num_class': n_classes if n_classes > 2 else None,
            'random_state': 42,
        }

        # Merge with user-provided kwargs
        # Extract XGBoost-specific parameters
        max_depth = kwargs.pop('max_depth', 6)
        n_estimators = kwargs.pop('n_estimators', 100)
        learning_rate = kwargs.pop('learning_rate', 0.3)

        xgb_params['max_depth'] = max_depth
        xgb_params['learning_rate'] = learning_rate

        # Create and train XGBoost classifier
        self.model_ = xgb.XGBClassifier(
            n_estimators=n_estimators,
            **xgb_params,
            **kwargs
        )

        self.model_.fit(X_array, y_array)

        # Calculate training accuracy
        train_predictions = self.model_.predict(X_array)
        train_accuracy = np.mean(train_predictions == y_array)

        # Return metrics
        return {
            'n_samples': X_array.shape[0],
            'n_features': X_array.shape[1],
            'n_classes': n_classes,
            'train_accuracy': float(train_accuracy)
        }

    def predict(self, X) -> np.ndarray:
        """
        Predict class labels for samples in X.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            Input data to predict.

        Returns
        -------
        np.ndarray of shape (n_samples,)
            Predicted class labels.

        Raises
        ------
        RuntimeError
            If model has not been trained yet.
        ValueError
            If X has wrong number of features.
        """
        self._check_is_trained()
        X_array = self._validate_input(X)

        predictions = self.model_.predict(X_array)
        return predictions

    def predict_proba(self, X) -> np.ndarray:
        """
        Predict class probabilities for samples in X.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            Input data to predict.

        Returns
        -------
        np.ndarray of shape (n_samples, n_classes)
            Predicted class probabilities. Each row sums to 1.0.

        Raises
        ------
        RuntimeError
            If model has not been trained yet.
        ValueError
            If X has wrong number of features.
        """
        self._check_is_trained()
        X_array = self._validate_input(X)

        probabilities = self.model_.predict_proba(X_array)
        return probabilities

    def save(self, filepath: str) -> None:
        """
        Save the trained model to a file.

        Parameters
        ----------
        filepath : str
            Path where the model should be saved.

        Raises
        ------
        RuntimeError
            If model has not been trained yet.
        """
        self._check_is_trained()

        # Save the XGBoost model
        self.model_.save_model(filepath)

        # Save metadata separately
        metadata_filepath = filepath + '.metadata.npz'
        np.savez(
            metadata_filepath,
            n_features=self.n_features_,
            classes=self.classes_
        )

    @classmethod
    def load(cls, filepath: str) -> 'GradientBoostingClassifier':
        """
        Load a trained model from a file.

        Parameters
        ----------
        filepath : str
            Path to the saved model file.

        Returns
        -------
        GradientBoostingClassifier
            Loaded classifier instance.

        Raises
        ------
        FileNotFoundError
            If the model file does not exist.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")

        # Create new instance
        classifier = cls()

        # Load the XGBoost model
        classifier.model_ = xgb.XGBClassifier()
        classifier.model_.load_model(filepath)

        # Load metadata
        metadata_filepath = filepath + '.metadata.npz'
        if os.path.exists(metadata_filepath):
            metadata = np.load(metadata_filepath, allow_pickle=True)
            classifier.n_features_ = int(metadata['n_features'])
            classifier.classes_ = metadata['classes']
        else:
            raise FileNotFoundError(f"Metadata file not found: {metadata_filepath}")

        return classifier

    def _convert_to_array(self, data) -> np.ndarray:
        """
        Convert input data to numpy array.

        Parameters
        ----------
        data : array-like
            Input data (numpy array, pandas DataFrame/Series, or list).

        Returns
        -------
        np.ndarray
            Converted numpy array.
        """
        if isinstance(data, pd.DataFrame):
            return data.values
        elif isinstance(data, pd.Series):
            return data.values
        elif isinstance(data, np.ndarray):
            return data
        else:
            return np.array(data)

    def _check_is_trained(self) -> None:
        """
        Check if the model has been trained.

        Raises
        ------
        RuntimeError
            If model has not been trained yet.
        """
        if self.model_ is None:
            raise RuntimeError("Model has not been trained yet. Call train() first.")

    def _validate_input(self, X) -> np.ndarray:
        """
        Validate input data for prediction.

        Parameters
        ----------
        X : array-like
            Input data to validate.

        Returns
        -------
        np.ndarray
            Validated numpy array.

        Raises
        ------
        ValueError
            If X has wrong number of features.
        """
        X_array = self._convert_to_array(X)

        # Check number of features
        if X_array.ndim == 1:
            X_array = X_array.reshape(1, -1)

        if X_array.shape[1] != self.n_features_:
            raise ValueError(
                f"Expected {self.n_features_} features, got {X_array.shape[1]}"
            )

        return X_array
