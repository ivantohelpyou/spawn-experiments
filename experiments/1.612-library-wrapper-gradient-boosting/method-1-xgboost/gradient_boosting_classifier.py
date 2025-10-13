"""
XGBoost Gradient Boosting Classifier Wrapper

A simple, user-friendly wrapper around XGBoost for classification tasks.

Example:
    >>> from gradient_boosting_classifier import GradientBoostingClassifier
    >>> import numpy as np
    >>>
    >>> # Prepare data
    >>> X_train = np.random.randn(100, 5)
    >>> y_train = (X_train[:, 0] + X_train[:, 1] > 0).astype(int)
    >>> X_test = np.random.randn(20, 5)
    >>>
    >>> # Train and predict
    >>> classifier = GradientBoostingClassifier()
    >>> metrics = classifier.train(X_train, y_train)
    >>> predictions = classifier.predict(X_test)
    >>> probabilities = classifier.predict_proba(X_test)
    >>>
    >>> # Save and load
    >>> classifier.save('model.json')
    >>> loaded = GradientBoostingClassifier.load('model.json')
"""

import numpy as np
import xgboost as xgb
import pickle
import os


class GradientBoostingClassifier:
    """
    A simplified wrapper around XGBoost for gradient boosting classification.

    Provides an easy-to-use interface for training, prediction, and model persistence.
    """

    def __init__(self):
        """Initialize an empty gradient boosting classifier."""
        self.model = None
        self._is_trained = False
        self.n_features_ = None
        self.classes_ = None
        self.n_classes_ = None

    def train(self, X, y, **kwargs):
        """
        Train the classifier on labeled data.

        Args:
            X: Training features (array-like, shape: (n_samples, n_features))
               Can be numpy array, pandas DataFrame, or list of lists
            y: Training labels (array-like, shape: (n_samples,))
               Can be numpy array, pandas Series, or list
            **kwargs: Optional XGBoost parameters:
                max_depth (int): Maximum tree depth (default: 6)
                learning_rate (float): Learning rate (default: 0.3)
                n_estimators (int): Number of boosting rounds (default: 100)
                objective (str): Loss function (auto-detected)

        Returns:
            dict: Training metrics including:
                - n_samples: Number of training samples
                - n_features: Number of features
                - n_classes: Number of unique classes
                - train_accuracy: Training accuracy (0.0-1.0)

        Raises:
            ValueError: If X or y is None, empty, or mismatched shapes
            ValueError: If y has < 2 unique classes
            ValueError: If X is not 2D
        """
        # Validate inputs
        if X is None or y is None:
            raise ValueError("X and y cannot be None")

        # Convert to numpy arrays
        X = self._to_numpy(X)
        y = self._to_numpy(y)

        if len(X) == 0 or len(y) == 0:
            raise ValueError("X and y cannot be empty")

        # Validate shapes
        if X.ndim != 2:
            raise ValueError(f"X must be 2D array, got shape {X.shape}")

        if y.ndim != 1:
            y = y.ravel()

        if len(X) != len(y):
            raise ValueError(f"X and y must have same length, got {len(X)} and {len(y)}")

        # Check for NaN values
        if np.isnan(X).any():
            raise ValueError("X contains NaN values")
        if np.isnan(y).any():
            raise ValueError("y contains NaN values")

        # Store metadata
        self.n_features_ = X.shape[1]
        self.classes_ = np.unique(y)
        self.n_classes_ = len(self.classes_)

        if self.n_classes_ < 2:
            raise ValueError(f"y must have at least 2 classes, got {self.n_classes_}")

        # Map labels to 0, 1, 2, ... for XGBoost
        label_map = {label: idx for idx, label in enumerate(self.classes_)}
        y_mapped = np.array([label_map[label] for label in y])

        # Set up XGBoost parameters
        params = {
            'max_depth': kwargs.get('max_depth', 6),
            'learning_rate': kwargs.get('learning_rate', 0.3),
            'n_estimators': kwargs.get('n_estimators', 100),
            'random_state': 42,
            'use_label_encoder': False,
            'eval_metric': 'logloss'
        }

        # Auto-detect objective based on number of classes
        if 'objective' in kwargs:
            params['objective'] = kwargs['objective']
        else:
            if self.n_classes_ == 2:
                params['objective'] = 'binary:logistic'
            else:
                params['objective'] = 'multi:softprob'
                params['num_class'] = self.n_classes_

        # Train model
        self.model = xgb.XGBClassifier(**params)
        self.model.fit(X, y_mapped)
        self._is_trained = True

        # Calculate training accuracy
        y_pred = self.model.predict(X)
        train_accuracy = np.mean(y_pred == y_mapped)

        return {
            'n_samples': len(X),
            'n_features': self.n_features_,
            'n_classes': self.n_classes_,
            'train_accuracy': float(train_accuracy)
        }

    def predict(self, X):
        """
        Predict class labels for samples.

        Args:
            X: Test features (array-like, shape: (n_samples, n_features))

        Returns:
            np.ndarray: Predicted class labels (shape: (n_samples,))

        Raises:
            RuntimeError: If model not trained yet
            ValueError: If X is None, empty, or has wrong number of features
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet. Call train() first.")

        if X is None:
            raise ValueError("X cannot be None")

        X = self._to_numpy(X)

        if len(X) == 0:
            raise ValueError("X cannot be empty")

        if X.ndim != 2:
            raise ValueError(f"X must be 2D array, got shape {X.shape}")

        if X.shape[1] != self.n_features_:
            raise ValueError(
                f"X has {X.shape[1]} features, expected {self.n_features_}"
            )

        # Predict and map back to original labels
        y_pred_mapped = self.model.predict(X)
        y_pred = np.array([self.classes_[int(idx)] for idx in y_pred_mapped])

        return y_pred

    def predict_proba(self, X):
        """
        Predict class probabilities for samples.

        Args:
            X: Test features (array-like, shape: (n_samples, n_features))

        Returns:
            np.ndarray: Class probabilities (shape: (n_samples, n_classes))
                       Each row sums to 1.0

        Raises:
            RuntimeError: If model not trained yet
            ValueError: If X is None, empty, or has wrong number of features
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet. Call train() first.")

        if X is None:
            raise ValueError("X cannot be None")

        X = self._to_numpy(X)

        if len(X) == 0:
            raise ValueError("X cannot be empty")

        if X.ndim != 2:
            raise ValueError(f"X must be 2D array, got shape {X.shape}")

        if X.shape[1] != self.n_features_:
            raise ValueError(
                f"X has {X.shape[1]} features, expected {self.n_features_}"
            )

        return self.model.predict_proba(X)

    def save(self, filepath):
        """
        Save trained model to disk.

        Args:
            filepath (str): Path to save the model

        Raises:
            RuntimeError: If model not trained yet
            OSError: If file cannot be written
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet. Call train() first.")

        # Save using pickle to preserve all state
        state = {
            'model': self.model,
            'n_features_': self.n_features_,
            'classes_': self.classes_,
            'n_classes_': self.n_classes_
        }

        try:
            with open(filepath, 'wb') as f:
                pickle.dump(state, f)
        except Exception as e:
            raise OSError(f"Failed to save model: {e}")

    @classmethod
    def load(cls, filepath):
        """
        Load trained model from disk.

        Args:
            filepath (str): Path to saved model file

        Returns:
            GradientBoostingClassifier: Loaded classifier instance

        Raises:
            FileNotFoundError: If file doesn't exist
            OSError: If file cannot be read or is corrupted
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")

        try:
            with open(filepath, 'rb') as f:
                state = pickle.load(f)

            # Create new instance and restore state
            instance = cls()
            instance.model = state['model']
            instance.n_features_ = state['n_features_']
            instance.classes_ = state['classes_']
            instance.n_classes_ = state['n_classes_']
            instance._is_trained = True

            return instance
        except Exception as e:
            raise OSError(f"Failed to load model: {e}")

    def _to_numpy(self, data):
        """Convert various data types to numpy array."""
        if hasattr(data, 'values'):  # pandas DataFrame/Series
            return data.values
        return np.array(data)
