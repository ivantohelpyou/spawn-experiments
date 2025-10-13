"""
Comprehensive tests for XGBoost Gradient Boosting Classifier Wrapper

Tests cover:
- Initialization
- Training with various input types
- Input validation
- Predictions (labels and probabilities)
- Serialization (save/load)
- Edge cases
- Error handling
"""

import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import tempfile
import os
from gradient_boosting_classifier import GradientBoostingClassifier


class TestInitialization:
    """Tests for classifier initialization."""

    def test_default_initialization(self):
        """Test initialization with default parameters."""
        classifier = GradientBoostingClassifier()
        assert classifier._model is None
        assert classifier._n_features is None
        assert classifier._classes is None

    def test_initialization_with_custom_parameters(self):
        """Test initialization with custom XGBoost parameters."""
        classifier = GradientBoostingClassifier(
            max_depth=5,
            learning_rate=0.1,
            n_estimators=50
        )
        assert classifier._xgb_params['max_depth'] == 5
        assert classifier._xgb_params['learning_rate'] == 0.1
        assert classifier._xgb_params['n_estimators'] == 50


class TestTraining:
    """Tests for the train method."""

    def test_train_with_numpy_arrays(self):
        """Test training with numpy arrays."""
        classifier = GradientBoostingClassifier()
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y = np.array([0, 1, 0, 1])

        metrics = classifier.train(X, y)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2
        assert 0.0 <= metrics['train_accuracy'] <= 1.0
        assert classifier._model is not None

    def test_train_with_lists(self):
        """Test training with Python lists."""
        classifier = GradientBoostingClassifier()
        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]

        metrics = classifier.train(X, y)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2
        assert classifier._model is not None

    def test_train_with_pandas(self):
        """Test training with pandas DataFrame and Series."""
        classifier = GradientBoostingClassifier()
        X = pd.DataFrame({'feature1': [1, 3, 5, 7], 'feature2': [2, 4, 6, 8]})
        y = pd.Series([0, 1, 0, 1])

        metrics = classifier.train(X, y)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2
        assert classifier._model is not None

    def test_train_binary_classification(self):
        """Test binary classification."""
        classifier = GradientBoostingClassifier()
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])
        y = np.array([0, 0, 0, 1, 1, 1])

        metrics = classifier.train(X, y)

        assert metrics['n_classes'] == 2
        assert len(classifier._classes) == 2

    def test_train_multiclass_classification(self):
        """Test multi-class classification."""
        classifier = GradientBoostingClassifier()
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])
        y = np.array([0, 1, 2, 0, 1, 2])

        metrics = classifier.train(X, y)

        assert metrics['n_classes'] == 3
        assert len(classifier._classes) == 3

    def test_train_with_string_labels(self):
        """Test training with string class labels."""
        classifier = GradientBoostingClassifier()
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y = np.array(['cat', 'dog', 'cat', 'dog'])

        metrics = classifier.train(X, y)

        assert metrics['n_classes'] == 2
        assert 'cat' in classifier._classes
        assert 'dog' in classifier._classes

    def test_train_high_dimensional_data(self):
        """Test training with high-dimensional data."""
        classifier = GradientBoostingClassifier()
        X = np.random.rand(50, 100)  # 50 samples, 100 features
        y = np.random.randint(0, 3, 50)  # 3 classes

        metrics = classifier.train(X, y)

        assert metrics['n_features'] == 100
        assert metrics['n_samples'] == 50

    def test_retrain_overwrites_model(self):
        """Test that retraining overwrites the previous model."""
        classifier = GradientBoostingClassifier()
        X1 = np.array([[1, 2], [3, 4]])
        y1 = np.array([0, 1])
        classifier.train(X1, y1)

        old_model = classifier._model

        X2 = np.array([[5, 6, 7], [8, 9, 10]])
        y2 = np.array([0, 1])
        classifier.train(X2, y2)

        assert classifier._model is not old_model
        assert classifier._n_features == 3


class TestTrainingValidation:
    """Tests for training input validation."""

    def test_train_with_none_X(self):
        """Test that training with None X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X cannot be None"):
            classifier.train(None, [0, 1])

    def test_train_with_none_y(self):
        """Test that training with None y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y cannot be None"):
            classifier.train([[1, 2]], None)

    def test_train_with_empty_X(self):
        """Test that training with empty X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X cannot be empty"):
            classifier.train([], [])

    def test_train_with_empty_y(self):
        """Test that training with empty y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y cannot be empty"):
            classifier.train([[1, 2]], [])

    def test_train_with_1d_X(self):
        """Test that training with 1D X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X must be 2-dimensional"):
            classifier.train([1, 2, 3], [0, 1, 0])

    def test_train_with_2d_y(self):
        """Test that training with 2D y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y must be 1-dimensional"):
            classifier.train([[1, 2], [3, 4]], [[0], [1]])

    def test_train_with_mismatched_samples(self):
        """Test that mismatched X and y shapes raise ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="must have the same number of samples"):
            classifier.train([[1, 2], [3, 4]], [0])

    def test_train_with_single_class(self):
        """Test that single class in y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="at least 2 unique classes"):
            classifier.train([[1, 2], [3, 4]], [0, 0])

    def test_train_with_non_numeric_X(self):
        """Test that non-numeric X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="numeric values"):
            classifier.train([['a', 'b'], ['c', 'd']], [0, 1])


class TestPrediction:
    """Tests for predict method."""

    def test_predict_without_training(self):
        """Test that prediction without training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained yet"):
            classifier.predict([[1, 2]])

    def test_predict_with_trained_model(self):
        """Test prediction with a trained model."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        predictions = classifier.predict(X_test)

        assert isinstance(predictions, np.ndarray)
        assert predictions.shape == (2,)
        assert all(pred in [0, 1] for pred in predictions)

    def test_predict_with_string_labels(self):
        """Test prediction returns original string labels."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array(['cat', 'dog', 'cat', 'dog'])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3]])
        predictions = classifier.predict(X_test)

        assert predictions[0] in ['cat', 'dog']

    def test_predict_with_lists(self):
        """Test prediction with list input."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        predictions = classifier.predict(X_test)

        assert predictions.shape == (2,)

    def test_predict_with_pandas(self):
        """Test prediction with pandas DataFrame."""
        classifier = GradientBoostingClassifier()
        X_train = pd.DataFrame({'f1': [1, 3, 5, 7], 'f2': [2, 4, 6, 8]})
        y_train = pd.Series([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = pd.DataFrame({'f1': [2, 6], 'f2': [3, 7]})
        predictions = classifier.predict(X_test)

        assert predictions.shape == (2,)

    def test_predict_multiclass(self):
        """Test prediction with multi-class classification."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])
        y_train = np.array([0, 1, 2, 0, 1, 2])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7], [10, 11]])
        predictions = classifier.predict(X_test)

        assert predictions.shape == (3,)
        assert all(pred in [0, 1, 2] for pred in predictions)


class TestPredictionValidation:
    """Tests for prediction input validation."""

    def test_predict_with_none_X(self):
        """Test that prediction with None X raises ValueError."""
        classifier = GradientBoostingClassifier()
        classifier.train([[1, 2], [3, 4]], [0, 1])

        with pytest.raises(ValueError, match="X cannot be None"):
            classifier.predict(None)

    def test_predict_with_empty_X(self):
        """Test that prediction with empty X raises ValueError."""
        classifier = GradientBoostingClassifier()
        classifier.train([[1, 2], [3, 4]], [0, 1])

        with pytest.raises(ValueError, match="X cannot be empty"):
            classifier.predict([])

    def test_predict_with_1d_X(self):
        """Test that prediction with 1D X raises ValueError."""
        classifier = GradientBoostingClassifier()
        classifier.train([[1, 2], [3, 4]], [0, 1])

        with pytest.raises(ValueError, match="X must be 2-dimensional"):
            classifier.predict([1, 2])

    def test_predict_with_mismatched_features(self):
        """Test that prediction with wrong feature count raises ValueError."""
        classifier = GradientBoostingClassifier()
        classifier.train([[1, 2], [3, 4]], [0, 1])

        with pytest.raises(ValueError, match="features, but model was trained with"):
            classifier.predict([[1, 2, 3]])


class TestPredictProba:
    """Tests for predict_proba method."""

    def test_predict_proba_without_training(self):
        """Test that predict_proba without training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained yet"):
            classifier.predict_proba([[1, 2]])

    def test_predict_proba_with_trained_model(self):
        """Test predict_proba with a trained model."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        probabilities = classifier.predict_proba(X_test)

        assert isinstance(probabilities, np.ndarray)
        assert probabilities.shape == (2, 2)  # 2 samples, 2 classes

    def test_predict_proba_sums_to_one(self):
        """Test that probabilities sum to 1.0 for each sample."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        probabilities = classifier.predict_proba(X_test)

        # Check each row sums to 1.0 (with small tolerance for floating point)
        row_sums = np.sum(probabilities, axis=1)
        assert np.allclose(row_sums, 1.0, atol=1e-6)

    def test_predict_proba_values_in_range(self):
        """Test that all probabilities are in [0, 1]."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        probabilities = classifier.predict_proba(X_test)

        assert np.all(probabilities >= 0.0)
        assert np.all(probabilities <= 1.0)

    def test_predict_proba_multiclass(self):
        """Test predict_proba with multi-class classification."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])
        y_train = np.array([0, 1, 2, 0, 1, 2])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        probabilities = classifier.predict_proba(X_test)

        assert probabilities.shape == (2, 3)  # 2 samples, 3 classes
        assert np.allclose(np.sum(probabilities, axis=1), 1.0, atol=1e-6)

    def test_predict_proba_matches_predict(self):
        """Test that argmax of predict_proba matches predict."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3], [6, 7]])
        predictions = classifier.predict(X_test)
        probabilities = classifier.predict_proba(X_test)

        proba_predictions = classifier._classes[np.argmax(probabilities, axis=1)]
        assert np.array_equal(predictions, proba_predictions)


class TestSerialization:
    """Tests for save and load methods."""

    def test_save_without_training(self):
        """Test that saving without training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained yet"):
            classifier.save('model.json')

    def test_save_with_empty_filepath(self):
        """Test that saving with empty filepath raises ValueError."""
        classifier = GradientBoostingClassifier()
        classifier.train([[1, 2], [3, 4]], [0, 1])

        with pytest.raises(ValueError, match="filepath cannot be empty"):
            classifier.save('')

    def test_save_and_load_roundtrip(self):
        """Test that model can be saved and loaded correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')

            # Train and save
            classifier = GradientBoostingClassifier()
            X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
            y_train = np.array([0, 1, 0, 1])
            classifier.train(X_train, y_train)
            classifier.save(filepath)

            # Load
            loaded_classifier = GradientBoostingClassifier.load(filepath)

            # Verify metadata
            assert loaded_classifier._n_features == classifier._n_features
            assert np.array_equal(loaded_classifier._classes, classifier._classes)

    def test_predictions_match_after_load(self):
        """Test that predictions match before and after save/load."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')

            # Train and save
            classifier = GradientBoostingClassifier()
            X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
            y_train = np.array([0, 1, 0, 1])
            classifier.train(X_train, y_train)

            X_test = np.array([[2, 3], [6, 7]])
            original_predictions = classifier.predict(X_test)
            original_proba = classifier.predict_proba(X_test)

            classifier.save(filepath)

            # Load and predict
            loaded_classifier = GradientBoostingClassifier.load(filepath)
            loaded_predictions = loaded_classifier.predict(X_test)
            loaded_proba = loaded_classifier.predict_proba(X_test)

            assert np.array_equal(original_predictions, loaded_predictions)
            assert np.allclose(original_proba, loaded_proba)

    def test_load_nonexistent_file(self):
        """Test that loading non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError, match="File not found"):
            GradientBoostingClassifier.load('nonexistent_model.json')

    def test_load_with_empty_filepath(self):
        """Test that loading with empty filepath raises ValueError."""
        with pytest.raises(ValueError, match="filepath cannot be empty"):
            GradientBoostingClassifier.load('')

    def test_save_creates_parent_directories(self):
        """Test that save creates parent directories if needed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'subdir', 'model.json')

            classifier = GradientBoostingClassifier()
            classifier.train([[1, 2], [3, 4]], [0, 1])
            classifier.save(filepath)

            assert os.path.exists(filepath)
            assert os.path.exists(os.path.dirname(filepath))


class TestEdgeCases:
    """Tests for edge cases."""

    def test_single_sample_prediction(self):
        """Test prediction with a single sample."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])
        classifier.train(X_train, y_train)

        X_test = np.array([[2, 3]])
        predictions = classifier.predict(X_test)

        assert predictions.shape == (1,)

    def test_single_feature(self):
        """Test training and prediction with single feature."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1], [2], [3], [4]])
        y_train = np.array([0, 1, 0, 1])
        metrics = classifier.train(X_train, y_train)

        assert metrics['n_features'] == 1

        X_test = np.array([[2.5]])
        predictions = classifier.predict(X_test)
        assert predictions.shape == (1,)

    def test_many_classes(self):
        """Test with many classes (10+)."""
        classifier = GradientBoostingClassifier()
        n_samples = 100
        n_classes = 10
        X_train = np.random.rand(n_samples, 5)
        y_train = np.random.randint(0, n_classes, n_samples)

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_classes'] <= n_classes  # May be less if not all classes present

    def test_unbalanced_classes(self):
        """Test with unbalanced class distribution."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12], [13, 14], [15, 16]])
        y_train = np.array([0, 0, 0, 0, 0, 0, 1, 1])  # Highly unbalanced

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_classes'] == 2

        X_test = np.array([[2, 3]])
        predictions = classifier.predict(X_test)
        assert predictions.shape == (1,)

    def test_integer_class_labels(self):
        """Test with integer class labels (not 0, 1, 2, ...)."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([10, 20, 10, 20])  # Non-sequential integers

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_classes'] == 2
        assert 10 in classifier._classes
        assert 20 in classifier._classes

        X_test = np.array([[2, 3]])
        predictions = classifier.predict(X_test)
        assert predictions[0] in [10, 20]

    def test_float_features(self):
        """Test with float features."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1.5, 2.3], [3.7, 4.2], [5.1, 6.8], [7.9, 8.4]])
        y_train = np.array([0, 1, 0, 1])

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_samples'] == 4

        X_test = np.array([[2.5, 3.0]])
        predictions = classifier.predict(X_test)
        assert predictions.shape == (1,)

    def test_large_dataset(self):
        """Test with a larger dataset."""
        classifier = GradientBoostingClassifier()
        n_samples = 1000
        n_features = 20
        X_train = np.random.rand(n_samples, n_features)
        y_train = np.random.randint(0, 3, n_samples)

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_samples'] == n_samples
        assert metrics['n_features'] == n_features

        X_test = np.random.rand(10, n_features)
        predictions = classifier.predict(X_test)
        assert predictions.shape == (10,)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
