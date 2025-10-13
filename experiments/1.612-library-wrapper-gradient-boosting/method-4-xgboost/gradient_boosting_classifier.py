"""
XGBoost Gradient Boosting Classifier Wrapper
Provides a simplified API for XGBoost classification.
"""
import numpy as np
import xgboost as xgb
import os


class GradientBoostingClassifier:
    """
    A wrapper around XGBoost for gradient boosting classification.

    Supports binary and multi-class classification with a simple API.
    """

    def __init__(self):
        """Initialize an untrained classifier."""
        self._model = None
        self._n_features = None
        self._is_trained = False

    def train(self, X, y, **kwargs):
        """
        Train the classifier on the provided data.

        Args:
            X: 2D array-like of shape (n_samples, n_features)
               Training features. Can be list, numpy array, or pandas DataFrame.
            y: 1D array-like of shape (n_samples,)
               Target labels. Can be list, numpy array, or pandas Series.
            **kwargs: Additional parameters to pass to XGBoost

        Returns:
            dict: Training metrics including:
                - n_samples: Number of training samples
                - n_features: Number of features
                - n_classes: Number of unique classes
                - train_accuracy: Training accuracy

        Raises:
            ValueError: If inputs are invalid (None, empty, wrong shape,
                       shape mismatch, or < 2 classes)
        """
        # Validate inputs
        if X is None or y is None:
            raise ValueError("X and y cannot be None")

        # Convert to numpy arrays
        X = self._to_numpy(X)
        y = self._to_numpy(y)

        # Check if empty
        if X.size == 0 or y.size == 0:
            raise ValueError("X and y cannot be empty")

        # Check X is 2D
        if X.ndim != 2:
            raise ValueError("X must be 2D")

        # Check shapes match
        if X.shape[0] != y.shape[0]:
            raise ValueError("Number of samples in X and y must match")

        # Check at least 2 classes
        unique_classes = np.unique(y)
        if len(unique_classes) < 2:
            raise ValueError("y must have at least 2 classes")

        # Store number of features
        self._n_features = X.shape[1]

        # Determine objective based on number of classes
        n_classes = len(unique_classes)
        if n_classes == 2:
            objective = 'binary:logistic'
        else:
            objective = 'multi:softprob'

        # Prepare XGBoost parameters
        params = {
            'objective': objective,
            'eval_metric': 'logloss'
        }
        params.update(kwargs)

        # Train the model
        if n_classes == 2:
            self._model = xgb.XGBClassifier(**params)
        else:
            params['num_class'] = n_classes
            self._model = xgb.XGBClassifier(**params)

        self._model.fit(X, y)
        self._is_trained = True

        # Calculate training accuracy
        train_predictions = self._model.predict(X)
        train_accuracy = np.mean(train_predictions == y)

        return {
            'n_samples': X.shape[0],
            'n_features': X.shape[1],
            'n_classes': n_classes,
            'train_accuracy': float(train_accuracy)
        }

    def predict(self, X):
        """
        Make class predictions for input data.

        Args:
            X: 2D array-like of shape (n_samples, n_features)
               Features to predict. Can be list, numpy array, or pandas DataFrame.

        Returns:
            np.ndarray: Predicted class labels

        Raises:
            RuntimeError: If model has not been trained
            ValueError: If X has wrong number of features
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet")

        X = self._to_numpy(X)

        # Validate features
        if X.shape[1] != self._n_features:
            raise ValueError(
                f"X has {X.shape[1]} features, but model was trained with "
                f"{self._n_features} features"
            )

        return self._model.predict(X)

    def predict_proba(self, X):
        """
        Predict class probabilities for input data.

        Args:
            X: 2D array-like of shape (n_samples, n_features)
               Features to predict. Can be list, numpy array, or pandas DataFrame.

        Returns:
            np.ndarray: Predicted probabilities of shape (n_samples, n_classes)
                       Each row sums to 1.0

        Raises:
            RuntimeError: If model has not been trained
            ValueError: If X has wrong number of features
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet")

        X = self._to_numpy(X)

        # Validate features
        if X.shape[1] != self._n_features:
            raise ValueError(
                f"X has {X.shape[1]} features, but model was trained with "
                f"{self._n_features} features"
            )

        return self._model.predict_proba(X)

    def save(self, filepath):
        """
        Save the trained model to a file.

        Args:
            filepath: Path where model will be saved

        Raises:
            RuntimeError: If model has not been trained
        """
        if not self._is_trained:
            raise RuntimeError("Model has not been trained yet")

        self._model.save_model(filepath)

    @classmethod
    def load(cls, filepath):
        """
        Load a trained model from a file.

        Args:
            filepath: Path to the saved model file

        Returns:
            GradientBoostingClassifier: Loaded classifier instance

        Raises:
            FileNotFoundError: If file does not exist
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")

        # Create a new instance
        instance = cls()

        # Load the XGBoost model
        instance._model = xgb.XGBClassifier()
        instance._model.load_model(filepath)

        # Extract n_features from the loaded model
        instance._n_features = instance._model.n_features_in_
        instance._is_trained = True

        return instance

    @staticmethod
    def _to_numpy(data):
        """
        Convert data to numpy array.

        Args:
            data: Input data (list, numpy array, or pandas DataFrame/Series)

        Returns:
            np.ndarray: Converted data
        """
        if hasattr(data, 'values'):  # pandas DataFrame or Series
            return data.values
        return np.array(data)
