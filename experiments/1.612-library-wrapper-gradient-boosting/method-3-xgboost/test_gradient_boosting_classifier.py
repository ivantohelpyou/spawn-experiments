"""
Comprehensive test suite for XGBoost Gradient Boosting Classifier wrapper.
Written using Test-Driven Development (TDD) methodology.
"""

import pytest
import numpy as np
import pandas as pd
import os
import tempfile
from gradient_boosting_classifier import GradientBoostingClassifier


class TestInitialization:
    """Test classifier initialization."""

    def test_initialization_creates_instance(self):
        """Test that classifier can be instantiated."""
        classifier = GradientBoostingClassifier()
        assert classifier is not None

    def test_initialization_not_trained(self):
        """Test that newly initialized classifier is not trained."""
        classifier = GradientBoostingClassifier()
        assert not hasattr(classifier, 'model_') or classifier.model_ is None


class TestTrainingValidInputs:
    """Test training with valid inputs."""

    def test_train_binary_classification_lists(self):
        """Test training with binary classification using lists."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]

        metrics = classifier.train(X_train, y_train)

        assert metrics is not None
        assert isinstance(metrics, dict)
        assert 'n_samples' in metrics
        assert 'n_features' in metrics
        assert 'n_classes' in metrics
        assert 'train_accuracy' in metrics
        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2
        assert 0.0 <= metrics['train_accuracy'] <= 1.0

    def test_train_binary_classification_numpy(self):
        """Test training with binary classification using numpy arrays."""
        classifier = GradientBoostingClassifier()
        X_train = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y_train = np.array([0, 1, 0, 1])

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2

    def test_train_binary_classification_pandas(self):
        """Test training with binary classification using pandas."""
        classifier = GradientBoostingClassifier()
        X_train = pd.DataFrame([[1, 2], [3, 4], [5, 6], [7, 8]], columns=['a', 'b'])
        y_train = pd.Series([0, 1, 0, 1])

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2

    def test_train_multiclass_classification(self):
        """Test training with multi-class classification."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]]
        y_train = [0, 1, 2, 0, 1, 2]

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_samples'] == 6
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 3
        assert 0.0 <= metrics['train_accuracy'] <= 1.0

    def test_train_single_feature(self):
        """Test training with single feature."""
        classifier = GradientBoostingClassifier()
        X_train = [[1], [2], [3], [4]]
        y_train = [0, 1, 0, 1]

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_features'] == 1

    def test_train_many_features(self):
        """Test training with many features."""
        classifier = GradientBoostingClassifier()
        X_train = np.random.rand(20, 10)
        y_train = np.random.randint(0, 2, 20)

        metrics = classifier.train(X_train, y_train)

        assert metrics['n_features'] == 10
        assert metrics['n_samples'] == 20

    def test_train_with_kwargs(self):
        """Test training with additional kwargs passed to XGBoost."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]

        metrics = classifier.train(X_train, y_train, max_depth=3, n_estimators=50)

        assert metrics is not None


class TestTrainingValidation:
    """Test input validation during training."""

    def test_train_X_none_raises_error(self):
        """Test that None X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X cannot be None"):
            classifier.train(None, [0, 1])

    def test_train_y_none_raises_error(self):
        """Test that None y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y cannot be None"):
            classifier.train([[1, 2]], None)

    def test_train_X_empty_raises_error(self):
        """Test that empty X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X cannot be empty"):
            classifier.train([], [])

    def test_train_y_empty_raises_error(self):
        """Test that empty y raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y cannot be empty"):
            classifier.train([[1, 2]], [])

    def test_train_X_not_2d_raises_error(self):
        """Test that 1D X raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X must be 2-dimensional"):
            classifier.train([1, 2, 3, 4], [0, 1, 0, 1])

    def test_train_shape_mismatch_raises_error(self):
        """Test that X and y shape mismatch raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="X and y must have the same number of samples"):
            classifier.train([[1, 2], [3, 4]], [0])

    def test_train_single_class_raises_error(self):
        """Test that single class raises ValueError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="y must have at least 2 classes"):
            classifier.train([[1, 2], [3, 4]], [0, 0])

    def test_train_with_nan_raises_error(self):
        """Test that NaN values raise ValueError."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, np.nan], [5, 6]]
        y_train = [0, 1, 0]
        with pytest.raises(ValueError, match="X contains NaN values"):
            classifier.train(X_train, y_train)

    def test_train_with_inf_raises_error(self):
        """Test that infinite values raise ValueError."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, np.inf], [5, 6]]
        y_train = [0, 1, 0]
        with pytest.raises(ValueError, match="X contains infinite values"):
            classifier.train(X_train, y_train)


class TestPredictions:
    """Test prediction functionality."""

    def test_predict_before_train_raises_error(self):
        """Test that predict before training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="Model has not been trained yet"):
            classifier.predict([[1, 2]])

    def test_predict_returns_correct_shape(self):
        """Test that predict returns correct shape."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        predictions = classifier.predict(X_test)

        assert predictions.shape == (2,)
        assert isinstance(predictions, np.ndarray)

    def test_predict_returns_valid_classes(self):
        """Test that predict returns valid class labels."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        predictions = classifier.predict(X_test)

        assert all(p in [0, 1] for p in predictions)

    def test_predict_wrong_n_features_raises_error(self):
        """Test that predict with wrong number of features raises ValueError."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[1, 2, 3]]  # 3 features instead of 2
        with pytest.raises(ValueError, match="Expected 2 features"):
            classifier.predict(X_test)

    def test_predict_multiclass(self):
        """Test predictions for multi-class classification."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]]
        y_train = [0, 1, 2, 0, 1, 2]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7], [10, 11]]
        predictions = classifier.predict(X_test)

        assert predictions.shape == (3,)
        assert all(p in [0, 1, 2] for p in predictions)


class TestPredictProba:
    """Test probability prediction functionality."""

    def test_predict_proba_before_train_raises_error(self):
        """Test that predict_proba before training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="Model has not been trained yet"):
            classifier.predict_proba([[1, 2]])

    def test_predict_proba_returns_correct_shape(self):
        """Test that predict_proba returns correct shape."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        probabilities = classifier.predict_proba(X_test)

        assert probabilities.shape == (2, 2)
        assert isinstance(probabilities, np.ndarray)

    def test_predict_proba_sums_to_one(self):
        """Test that probabilities sum to 1.0 for each sample."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        probabilities = classifier.predict_proba(X_test)

        for prob_row in probabilities:
            assert np.isclose(prob_row.sum(), 1.0)

    def test_predict_proba_values_in_range(self):
        """Test that all probabilities are between 0 and 1."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        probabilities = classifier.predict_proba(X_test)

        assert np.all(probabilities >= 0.0)
        assert np.all(probabilities <= 1.0)

    def test_predict_proba_multiclass(self):
        """Test predict_proba for multi-class classification."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]]
        y_train = [0, 1, 2, 0, 1, 2]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        probabilities = classifier.predict_proba(X_test)

        assert probabilities.shape == (2, 3)
        for prob_row in probabilities:
            assert np.isclose(prob_row.sum(), 1.0)

    def test_predict_proba_wrong_n_features_raises_error(self):
        """Test that predict_proba with wrong number of features raises ValueError."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[1, 2, 3]]  # 3 features instead of 2
        with pytest.raises(ValueError, match="Expected 2 features"):
            classifier.predict_proba(X_test)


class TestSerialization:
    """Test save and load functionality."""

    def test_save_before_train_raises_error(self):
        """Test that save before training raises RuntimeError."""
        classifier = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="Model has not been trained yet"):
            classifier.save('model.json')

    def test_save_creates_file(self):
        """Test that save creates a file."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            assert os.path.exists(filepath)

    def test_load_nonexistent_file_raises_error(self):
        """Test that load with nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            GradientBoostingClassifier.load('nonexistent_file.json')

    def test_load_returns_classifier_instance(self):
        """Test that load returns a classifier instance."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            loaded = GradientBoostingClassifier.load(filepath)
            assert isinstance(loaded, GradientBoostingClassifier)

    def test_loaded_model_can_predict(self):
        """Test that loaded model can make predictions."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        original_predictions = classifier.predict(X_test)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            loaded = GradientBoostingClassifier.load(filepath)
            loaded_predictions = loaded.predict(X_test)

            np.testing.assert_array_equal(original_predictions, loaded_predictions)

    def test_loaded_model_can_predict_proba(self):
        """Test that loaded model can predict probabilities."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        original_probabilities = classifier.predict_proba(X_test)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            loaded = GradientBoostingClassifier.load(filepath)
            loaded_probabilities = loaded.predict_proba(X_test)

            np.testing.assert_array_almost_equal(original_probabilities, loaded_probabilities)

    def test_save_load_preserves_metadata(self):
        """Test that save/load preserves model metadata."""
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        classifier.train(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            loaded = GradientBoostingClassifier.load(filepath)

            # Check that metadata is preserved
            assert hasattr(loaded, 'n_features_')
            assert hasattr(loaded, 'classes_')


class TestIntegration:
    """Integration tests for complete workflows."""

    def test_complete_workflow(self):
        """Test complete train-predict-save-load workflow."""
        # Train
        classifier = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        metrics = classifier.train(X_train, y_train)

        # Predict
        X_test = [[2, 3], [6, 7]]
        predictions = classifier.predict(X_test)
        probabilities = classifier.predict_proba(X_test)

        # Save and load
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.json')
            classifier.save(filepath)
            loaded = GradientBoostingClassifier.load(filepath)

            # Verify loaded model works
            loaded_predictions = loaded.predict(X_test)
            loaded_probabilities = loaded.predict_proba(X_test)

            np.testing.assert_array_equal(predictions, loaded_predictions)
            np.testing.assert_array_almost_equal(probabilities, loaded_probabilities)

    def test_retrain_model(self):
        """Test that a model can be retrained with new data."""
        classifier = GradientBoostingClassifier()

        # First training
        X_train1 = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train1 = [0, 1, 0, 1]
        classifier.train(X_train1, y_train1)

        # Second training
        X_train2 = [[2, 3], [4, 5], [6, 7], [8, 9], [10, 11]]
        y_train2 = [0, 1, 2, 0, 1]
        metrics = classifier.train(X_train2, y_train2)

        assert metrics['n_samples'] == 5
        assert metrics['n_classes'] == 3
