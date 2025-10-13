"""
Unified functional test suite for all 4 XGBoost wrapper implementations.

Tests all 4 methodologies against the same API requirements:
- Method 1: Immediate Implementation (manual)
- Method 2: Specification-Driven Development
- Method 3: Test-Driven Development
- Method 4: Adaptive TDD

Each implementation must pass all functional tests.
"""

import sys
import os
import numpy as np
import pandas as pd
import tempfile
import pytest

# Add implementation directories to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, 'method-1-xgboost'))
sys.path.insert(0, os.path.join(BASE_DIR, 'method-2-xgboost'))
sys.path.insert(0, os.path.join(BASE_DIR, 'method-3-xgboost'))
sys.path.insert(0, os.path.join(BASE_DIR, 'method-4-xgboost'))


def import_implementation(method_name):
    """Import a specific implementation."""
    if method_name == 'method-1':
        sys.path.insert(0, os.path.join(BASE_DIR, 'method-1-xgboost'))
    elif method_name == 'method-2':
        sys.path.insert(0, os.path.join(BASE_DIR, 'method-2-xgboost'))
    elif method_name == 'method-3':
        sys.path.insert(0, os.path.join(BASE_DIR, 'method-3-xgboost'))
    elif method_name == 'method-4':
        sys.path.insert(0, os.path.join(BASE_DIR, 'method-4-xgboost'))

    # Import the module
    from gradient_boosting_classifier import GradientBoostingClassifier

    # Remove from path to avoid conflicts
    sys.path.pop(0)

    return GradientBoostingClassifier


# Test data
np.random.seed(42)

# Binary classification
X_train_binary = np.random.randn(100, 5)
y_train_binary = (X_train_binary[:, 0] + X_train_binary[:, 1] > 0).astype(int)
X_test_binary = np.random.randn(20, 5)
y_test_binary = (X_test_binary[:, 0] + X_test_binary[:, 1] > 0).astype(int)

# Multi-class classification (3 classes)
X_train_multi = np.random.randn(150, 4)
y_train_multi = ((X_train_multi[:, 0] + X_train_multi[:, 1]) > 0).astype(int) + \
                ((X_train_multi[:, 2] + X_train_multi[:, 3]) > 0).astype(int)
X_test_multi = np.random.randn(30, 4)


METHODS = ['method-1', 'method-2', 'method-3', 'method-4']


class TestBasicFunctionality:
    """Test basic API functionality for all implementations."""

    @pytest.mark.parametrize("method", METHODS)
    def test_import(self, method):
        """Test that the implementation can be imported."""
        try:
            GradientBoostingClassifier = import_implementation(method)
            assert GradientBoostingClassifier is not None
        except ImportError as e:
            pytest.fail(f"{method} import failed: {e}")

    @pytest.mark.parametrize("method", METHODS)
    def test_initialization(self, method):
        """Test that classifier can be initialized."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        assert classifier is not None

    @pytest.mark.parametrize("method", METHODS)
    def test_train_binary(self, method):
        """Test training on binary classification data."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        metrics = classifier.train(X_train_binary, y_train_binary)

        assert isinstance(metrics, dict), "train() must return a dict"
        assert 'n_samples' in metrics
        assert 'n_features' in metrics
        assert 'n_classes' in metrics
        assert 'train_accuracy' in metrics

        assert metrics['n_samples'] == 100
        assert metrics['n_features'] == 5
        assert metrics['n_classes'] == 2
        assert 0.0 <= metrics['train_accuracy'] <= 1.0

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_binary(self, method):
        """Test prediction on binary classification."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_binary, y_train_binary)

        predictions = classifier.predict(X_test_binary)

        assert isinstance(predictions, np.ndarray)
        assert predictions.shape == (20,)
        assert set(predictions).issubset({0, 1})

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_proba_binary(self, method):
        """Test probability prediction on binary classification."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_binary, y_train_binary)

        probabilities = classifier.predict_proba(X_test_binary)

        assert isinstance(probabilities, np.ndarray)
        assert probabilities.shape == (20, 2)

        # Check probabilities sum to 1.0
        prob_sums = probabilities.sum(axis=1)
        np.testing.assert_allclose(prob_sums, 1.0, rtol=1e-5)

        # Check probabilities are in [0, 1]
        assert (probabilities >= 0).all()
        assert (probabilities <= 1).all()

    @pytest.mark.parametrize("method", METHODS)
    def test_train_multiclass(self, method):
        """Test training on multi-class classification data."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        metrics = classifier.train(X_train_multi, y_train_multi)

        assert metrics['n_samples'] == 150
        assert metrics['n_features'] == 4
        assert metrics['n_classes'] == 3
        assert 0.0 <= metrics['train_accuracy'] <= 1.0

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_multiclass(self, method):
        """Test prediction on multi-class classification."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_multi, y_train_multi)

        predictions = classifier.predict(X_test_multi)

        assert isinstance(predictions, np.ndarray)
        assert predictions.shape == (30,)
        assert set(predictions).issubset({0, 1, 2})

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_proba_multiclass(self, method):
        """Test probability prediction on multi-class classification."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_multi, y_train_multi)

        probabilities = classifier.predict_proba(X_test_multi)

        assert isinstance(probabilities, np.ndarray)
        assert probabilities.shape == (30, 3)

        # Check probabilities sum to 1.0
        prob_sums = probabilities.sum(axis=1)
        np.testing.assert_allclose(prob_sums, 1.0, rtol=1e-5)


class TestInputTypes:
    """Test different input data types."""

    @pytest.mark.parametrize("method", METHODS)
    def test_train_with_lists(self, method):
        """Test training with Python lists."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]

        metrics = classifier.train(X, y)
        assert metrics['n_samples'] == 4
        assert metrics['n_features'] == 2

    @pytest.mark.parametrize("method", METHODS)
    def test_train_with_pandas(self, method):
        """Test training with pandas DataFrame/Series."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        X = pd.DataFrame(X_train_binary, columns=[f'f{i}' for i in range(5)])
        y = pd.Series(y_train_binary)

        metrics = classifier.train(X, y)
        assert metrics['n_samples'] == 100
        assert metrics['n_features'] == 5


class TestSerialization:
    """Test save/load functionality."""

    @pytest.mark.parametrize("method", METHODS)
    def test_save_and_load(self, method):
        """Test that model can be saved and loaded."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_binary, y_train_binary)

        # Save model
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as f:
            filepath = f.name

        try:
            classifier.save(filepath)
            assert os.path.exists(filepath)

            # Load model
            loaded = GradientBoostingClassifier.load(filepath)
            assert loaded is not None

            # Test predictions match
            orig_pred = classifier.predict(X_test_binary)
            loaded_pred = loaded.predict(X_test_binary)
            np.testing.assert_array_equal(orig_pred, loaded_pred)

            # Test probabilities match
            orig_proba = classifier.predict_proba(X_test_binary)
            loaded_proba = loaded.predict_proba(X_test_binary)
            np.testing.assert_allclose(orig_proba, loaded_proba, rtol=1e-5)
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
                # Some implementations may create additional files
                json_path = filepath.replace('.pkl', '.json')
                meta_path = filepath.replace('.pkl', '_meta.npz')
                if os.path.exists(json_path):
                    os.remove(json_path)
                if os.path.exists(meta_path):
                    os.remove(meta_path)


class TestValidation:
    """Test input validation and error handling."""

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_before_train(self, method):
        """Test that predict before train raises error."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        with pytest.raises(RuntimeError):
            classifier.predict(X_test_binary)

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_proba_before_train(self, method):
        """Test that predict_proba before train raises error."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        with pytest.raises(RuntimeError):
            classifier.predict_proba(X_test_binary)

    @pytest.mark.parametrize("method", METHODS)
    def test_save_before_train(self, method):
        """Test that save before train raises error."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        with pytest.raises(RuntimeError):
            classifier.save('dummy.pkl')

    @pytest.mark.parametrize("method", METHODS)
    def test_train_with_empty_data(self, method):
        """Test that empty data raises ValueError."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        with pytest.raises(ValueError):
            classifier.train([], [])

    @pytest.mark.parametrize("method", METHODS)
    def test_train_with_shape_mismatch(self, method):
        """Test that shape mismatch raises ValueError."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()

        X = [[1, 2], [3, 4], [5, 6]]
        y = [0, 1]  # Mismatch: 3 samples in X, 2 in y

        with pytest.raises(ValueError):
            classifier.train(X, y)

    @pytest.mark.parametrize("method", METHODS)
    def test_predict_with_wrong_features(self, method):
        """Test that wrong number of features raises ValueError."""
        GradientBoostingClassifier = import_implementation(method)
        classifier = GradientBoostingClassifier()
        classifier.train(X_train_binary, y_train_binary)  # 5 features

        X_wrong = np.random.randn(10, 3)  # 3 features instead of 5

        with pytest.raises(ValueError):
            classifier.predict(X_wrong)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
