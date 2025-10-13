"""
Strategic tests for GradientBoostingClassifier wrapper.
Focus: HIGH-RISK areas only (15-20 tests)
"""
import pytest
import numpy as np
import pandas as pd
import os
import tempfile
from gradient_boosting_classifier import GradientBoostingClassifier


class TestStateManagement:
    """HIGH-RISK: Predict before train should fail"""

    def test_predict_before_train_raises_error(self):
        """Predicting before training should raise RuntimeError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained"):
            clf.predict([[1, 2]])

    def test_predict_proba_before_train_raises_error(self):
        """Predict_proba before training should raise RuntimeError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained"):
            clf.predict_proba([[1, 2]])

    def test_save_before_train_raises_error(self):
        """Saving before training should raise RuntimeError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(RuntimeError, match="not been trained"):
            clf.save('model.json')


class TestInputValidation:
    """HIGH-RISK: Invalid inputs should be caught early"""

    def test_train_with_none_X_raises_error(self):
        """Training with None X should raise ValueError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="cannot be None"):
            clf.train(None, [0, 1])

    def test_train_with_none_y_raises_error(self):
        """Training with None y should raise ValueError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="cannot be None"):
            clf.train([[1, 2]], None)

    def test_train_with_empty_X_raises_error(self):
        """Training with empty X should raise ValueError"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="cannot be empty"):
            clf.train([], [])

    def test_train_with_1d_X_raises_error(self):
        """X must be 2D"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="must be 2D"):
            clf.train([1, 2, 3], [0, 1, 0])

    def test_train_with_shape_mismatch_raises_error(self):
        """X and y must have same number of samples"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="must match"):
            clf.train([[1, 2], [3, 4]], [0])

    def test_train_with_single_class_raises_error(self):
        """y must have at least 2 classes"""
        clf = GradientBoostingClassifier()
        with pytest.raises(ValueError, match="at least 2"):
            clf.train([[1, 2], [3, 4]], [0, 0])

    def test_predict_with_wrong_features_raises_error(self):
        """Predict with wrong number of features should fail"""
        clf = GradientBoostingClassifier()
        clf.train([[1, 2], [3, 4]], [0, 1])
        with pytest.raises(ValueError, match="features"):
            clf.predict([[1, 2, 3]])


class TestTypeHandling:
    """HIGH-RISK: Must handle numpy, pandas, and lists"""

    def test_train_with_lists(self):
        """Should accept plain Python lists"""
        clf = GradientBoostingClassifier()
        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]
        metrics = clf.train(X, y)
        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2

    def test_train_with_numpy(self):
        """Should accept numpy arrays"""
        clf = GradientBoostingClassifier()
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y = np.array([0, 1, 0, 1])
        metrics = clf.train(X, y)
        assert metrics['n_samples'] == 4

    def test_train_with_pandas(self):
        """Should accept pandas DataFrames"""
        clf = GradientBoostingClassifier()
        X = pd.DataFrame([[1, 2], [3, 4], [5, 6], [7, 8]])
        y = pd.Series([0, 1, 0, 1])
        metrics = clf.train(X, y)
        assert metrics['n_samples'] == 4


class TestMultiClassClassification:
    """HIGH-RISK: Binary and multi-class must both work"""

    def test_binary_classification(self):
        """Should handle binary classification"""
        clf = GradientBoostingClassifier()
        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]
        metrics = clf.train(X, y)
        assert metrics['n_classes'] == 2

        predictions = clf.predict([[2, 3]])
        assert predictions.shape == (1,)
        assert predictions[0] in [0, 1]

        proba = clf.predict_proba([[2, 3]])
        assert proba.shape == (1, 2)
        assert np.allclose(proba.sum(axis=1), 1.0)

    def test_multiclass_classification(self):
        """Should handle 3+ classes"""
        clf = GradientBoostingClassifier()
        X = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]]
        y = [0, 1, 2, 0, 1, 2]
        metrics = clf.train(X, y)
        assert metrics['n_classes'] == 3

        predictions = clf.predict([[2, 3]])
        assert predictions.shape == (1,)
        assert predictions[0] in [0, 1, 2]

        proba = clf.predict_proba([[2, 3]])
        assert proba.shape == (1, 3)
        assert np.allclose(proba.sum(axis=1), 1.0)


class TestSerialization:
    """HIGH-RISK: Save/load must preserve model state"""

    def test_save_and_load_preserves_predictions(self):
        """Loaded model should make same predictions"""
        clf = GradientBoostingClassifier()
        X_train = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y_train = [0, 1, 0, 1]
        clf.train(X_train, y_train)

        X_test = [[2, 3], [6, 7]]
        original_predictions = clf.predict(X_test)
        original_proba = clf.predict_proba(X_test)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filepath = f.name

        try:
            clf.save(filepath)
            loaded_clf = GradientBoostingClassifier.load(filepath)

            loaded_predictions = loaded_clf.predict(X_test)
            loaded_proba = loaded_clf.predict_proba(X_test)

            np.testing.assert_array_equal(original_predictions, loaded_predictions)
            np.testing.assert_array_almost_equal(original_proba, loaded_proba)
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_load_nonexistent_file_raises_error(self):
        """Loading non-existent file should raise FileNotFoundError"""
        with pytest.raises(FileNotFoundError):
            GradientBoostingClassifier.load('nonexistent_model.json')


class TestTrainingMetrics:
    """HIGH-RISK: Metrics should accurately reflect training data"""

    def test_train_returns_correct_metrics(self):
        """Training should return accurate metrics"""
        clf = GradientBoostingClassifier()
        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]
        metrics = clf.train(X, y)

        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2
        assert metrics['n_classes'] == 2
        assert 'train_accuracy' in metrics
        assert 0.0 <= metrics['train_accuracy'] <= 1.0
