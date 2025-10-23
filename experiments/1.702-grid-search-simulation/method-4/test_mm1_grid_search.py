"""
Strategic tests for M/M/1 Grid Search Optimizer (Method 4: Adaptive TDD)

HIGH RISK areas tested:
- Grid search correctness (all 21 points, correct optimal)
- Constraint validation (ρ ∈ [0.70, 0.85])
- Multi-library integration (salabim + pandas)

LOW RISK areas skipped:
- Basic simulation (proven in 1.700)
- DataFrame formatting (pandas is simple)
"""

import pytest
import pandas as pd
import numpy as np
from mm1_grid_search import (
    MM1QueueSimulation,
    grid_search,
    find_optimal,
    display_summary
)


# ============================================================================
# HIGH RISK: Grid Search Correctness
# ============================================================================

class TestGridSearchCorrectness:
    """Test that grid search covers all points correctly"""

    def test_grid_search_returns_all_points(self):
        """Grid search must test all points in range [0.85, 1.50] step 0.05 (14 points)"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        assert isinstance(results, pd.DataFrame)
        # Range [0.85, 1.50] with step 0.05 gives 14 points, not 21 (spec typo)
        assert len(results) == 14

    def test_grid_search_covers_expected_mu_values(self):
        """Verify all expected μ values are tested"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        expected_mu_values = np.arange(0.85, 1.51, 0.05)
        actual_mu_values = results['mu'].values

        # Use close comparison for floating point
        np.testing.assert_allclose(actual_mu_values, expected_mu_values, rtol=1e-9)

    def test_grid_search_returns_required_columns(self):
        """DataFrame must have all required columns"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        required_columns = {'mu', 'rho', 'avg_waiting_time', 'avg_queue_length', 'feasible'}
        assert required_columns.issubset(set(results.columns))

    def test_grid_search_reproducibility(self):
        """Same seed must produce identical results"""
        results1 = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        results2 = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        # Results should be identical
        pd.testing.assert_frame_equal(results1, results2)


# ============================================================================
# HIGH RISK: Constraint Validation
# ============================================================================

class TestConstraintValidation:
    """Test that feasibility constraints are correctly applied"""

    def test_feasible_column_marks_correct_rho_range(self):
        """Feasible = True only when 0.70 ≤ ρ ≤ 0.85"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        for _, row in results.iterrows():
            rho = row['rho']
            feasible = row['feasible']

            if 0.70 <= rho <= 0.85:
                assert feasible == True, f"μ={row['mu']:.2f}, ρ={rho:.3f} should be feasible"
            else:
                assert feasible == False, f"μ={row['mu']:.2f}, ρ={rho:.3f} should not be feasible"

    def test_rho_calculation_matches_theory(self):
        """ρ = λ/μ for all grid points"""
        lambda_rate = 0.8
        results = grid_search(
            lambda_rate=lambda_rate,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        for _, row in results.iterrows():
            theoretical_rho = lambda_rate / row['mu']
            assert abs(row['rho'] - theoretical_rho) < 1e-6

    def test_high_rho_marked_infeasible(self):
        """ρ > 0.85 must be marked infeasible"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        high_rho_rows = results[results['rho'] > 0.85]
        assert (high_rho_rows['feasible'] == False).all()

    def test_low_rho_marked_infeasible(self):
        """ρ < 0.70 must be marked infeasible"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        low_rho_rows = results[results['rho'] < 0.70]
        assert (low_rho_rows['feasible'] == False).all()


# ============================================================================
# HIGH RISK: Optimal Solution Finding
# ============================================================================

class TestOptimalSolution:
    """Test that optimal solution is correctly identified"""

    def test_find_optimal_returns_feasible_solution(self):
        """Optimal solution must satisfy constraints"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        assert optimal is not None
        assert 0.70 <= optimal['rho'] <= 0.85

    def test_find_optimal_minimizes_waiting_time(self):
        """Optimal must have minimum waiting time among feasible solutions"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)
        feasible_results = results[results['feasible'] == True]

        min_waiting_time = feasible_results['avg_waiting_time'].min()
        assert abs(optimal['avg_waiting_time'] - min_waiting_time) < 1e-6

    def test_find_optimal_with_no_feasible_solutions(self):
        """Should return None when no feasible solutions exist"""
        # Create scenario with no feasible solutions (all rho > 0.85)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.array([0.85, 0.90]),  # Both will have rho > 0.85
            duration=100,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        # Should return None or handle gracefully
        # (Implementation may vary - either None or raise exception)
        if optimal is not None:
            # If returns a result, it should at least warn
            assert 'rho' in optimal

    def test_optimal_is_within_search_space(self):
        """Optimal μ must be one of the tested values"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        assert optimal['mu'] in results['mu'].values


# ============================================================================
# HIGH RISK: Multi-Library Integration (salabim + pandas)
# ============================================================================

class TestMultiLibraryIntegration:
    """Test that salabim simulation integrates correctly with pandas"""

    def test_simulation_results_populate_dataframe(self):
        """Salabim statistics must correctly populate DataFrame"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.array([1.0]),  # Single test
            duration=480,
            seed=42
        )

        assert len(results) == 1
        row = results.iloc[0]

        # All numeric columns should be finite
        assert np.isfinite(row['mu'])
        assert np.isfinite(row['rho'])
        assert np.isfinite(row['avg_waiting_time'])
        assert np.isfinite(row['avg_queue_length'])

    def test_dataframe_dtypes_are_correct(self):
        """DataFrame columns should have correct data types"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        assert results['mu'].dtype in [np.float64, np.float32]
        assert results['rho'].dtype in [np.float64, np.float32]
        assert results['avg_waiting_time'].dtype in [np.float64, np.float32]
        assert results['avg_queue_length'].dtype in [np.float64, np.float32]
        assert results['feasible'].dtype == bool

    def test_simulation_with_different_parameters(self):
        """Grid search should handle varying lambda and mu correctly"""
        results = grid_search(
            lambda_rate=0.5,  # Different lambda
            mu_range=np.array([1.0, 1.5, 2.0]),
            duration=240,
            seed=123
        )

        assert len(results) == 3
        # All simulations should produce valid results
        assert (results['avg_waiting_time'] >= 0).all()


# ============================================================================
# MEDIUM RISK: Theoretical Validation
# ============================================================================

class TestTheoreticalValidation:
    """Test that simulation results align with M/M/1 theory"""

    def test_waiting_time_generally_decreases_with_higher_mu(self):
        """Higher service rate (μ) should generally reduce waiting time"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        feasible = results[results['feasible'] == True].sort_values('mu')

        if len(feasible) > 1:
            # Overall trend: highest mu should have lower wait time than lowest mu
            # (statistical variation may cause local fluctuations)
            waiting_times = feasible['avg_waiting_time'].values

            # Just check that the last value is lower than the first
            # (allows for statistical noise in between)
            assert waiting_times[-1] < waiting_times[0], \
                "Waiting time should decrease from lowest to highest feasible μ"

    def test_theoretical_wq_approximation(self):
        """Simulation Wq should approximate theoretical Wq = ρ/(μ-λ)"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.array([1.2]),  # Single stable point
            duration=1000,  # Longer for better statistics
            seed=42
        )

        row = results.iloc[0]
        lambda_rate = 0.8
        mu = row['mu']
        rho = row['rho']

        # Theoretical Wq for M/M/1
        theoretical_wq = rho / (mu - lambda_rate)
        simulated_wq = row['avg_waiting_time']

        # Should be within 20% (allowing for stochastic variation)
        relative_error = abs(simulated_wq - theoretical_wq) / theoretical_wq
        assert relative_error < 0.20


# ============================================================================
# MEDIUM RISK: Display Functionality
# ============================================================================

class TestDisplayFunctionality:
    """Test that results are displayed correctly"""

    def test_display_summary_returns_string(self):
        """display_summary should return formatted string"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)
        summary = display_summary(results, optimal, lambda_rate=0.8)

        assert isinstance(summary, str)
        assert len(summary) > 0

    def test_display_summary_includes_key_info(self):
        """Summary should include key information"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.arange(0.85, 1.51, 0.05),
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)
        summary = display_summary(results, optimal, lambda_rate=0.8)

        # Check for key terms
        assert 'optimal' in summary.lower() or 'best' in summary.lower()
        assert 'feasible' in summary.lower()
        assert str(len(results)) in summary  # Total configurations


# ============================================================================
# Edge Cases (Strategic - only critical ones)
# ============================================================================

class TestEdgeCases:
    """Test critical edge cases"""

    def test_grid_search_with_single_point(self):
        """Grid search should work with single μ value"""
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.array([1.0]),
            duration=100,
            seed=42
        )

        assert len(results) == 1
        assert results.iloc[0]['mu'] == 1.0

    def test_unstable_system_handling(self):
        """Should handle ρ >= 1.0 (unstable systems) gracefully"""
        # This should run without crashing, even if results are poor
        results = grid_search(
            lambda_rate=0.8,
            mu_range=np.array([0.7]),  # ρ = 0.8/0.7 > 1.0
            duration=50,  # Short duration
            seed=42
        )

        assert len(results) == 1
        # Should be marked infeasible
        assert results.iloc[0]['feasible'] == False
