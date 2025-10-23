"""
Test suite for M/M/1 Queue Grid Search Optimizer
Method 3: Pure Test-Driven Development

Test Strategy:
1. Test M/M/1 simulation component works
2. Test grid search executes all 21 points
3. Test feasibility filtering (rho constraint)
4. Test optimal selection (minimum Wq)
5. Test reproducibility (seed=42)
6. Test DataFrame structure
"""

import pytest
import pandas as pd
import numpy as np
from mm1_grid_search import (
    MM1Simulation,
    grid_search,
    find_optimal,
    calculate_theoretical_metrics
)


class TestMM1Simulation:
    """Test the M/M/1 queue simulation component"""

    def test_simulation_runs_successfully(self):
        """Test that simulation executes without errors"""
        sim = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=480, seed=42)
        results = sim.run()

        assert results is not None
        assert isinstance(results, dict)

    def test_simulation_returns_required_metrics(self):
        """Test that simulation returns all required metrics"""
        sim = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=480, seed=42)
        results = sim.run()

        required_keys = ['mu', 'rho', 'Wq', 'Lq']
        for key in required_keys:
            assert key in results, f"Missing required metric: {key}"

    def test_simulation_calculates_utilization_correctly(self):
        """Test that rho = lambda / mu (approximately)"""
        lambda_rate = 0.8
        mu_rate = 1.0
        expected_rho = lambda_rate / mu_rate

        sim = MM1Simulation(lambda_rate=lambda_rate, mu_rate=mu_rate, duration=480, seed=42)
        results = sim.run()

        # Allow 20% tolerance for statistical variation in finite simulation
        assert abs(results['rho'] - expected_rho) < 0.16, \
            f"Utilization {results['rho']} differs too much from theoretical {expected_rho}"

    def test_simulation_is_reproducible(self):
        """Test that same seed produces same results"""
        sim1 = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=480, seed=42)
        results1 = sim1.run()

        sim2 = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=480, seed=42)
        results2 = sim2.run()

        assert results1['Wq'] == results2['Wq'], "Same seed should produce same waiting time"
        assert results1['Lq'] == results2['Lq'], "Same seed should produce same queue length"

    def test_simulation_metrics_are_positive(self):
        """Test that all metrics are non-negative"""
        sim = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=480, seed=42)
        results = sim.run()

        assert results['Wq'] >= 0, "Waiting time cannot be negative"
        assert results['Lq'] >= 0, "Queue length cannot be negative"
        assert results['rho'] >= 0, "Utilization cannot be negative"


class TestGridSearch:
    """Test the grid search functionality"""

    def test_grid_search_executes_all_points(self):
        """Test that grid search runs all 21 parameter combinations"""
        mu_range = np.linspace(0.85, 1.50, 21)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        assert len(results) == 21, f"Expected 21 grid points, got {len(results)}"

    def test_grid_search_returns_dataframe(self):
        """Test that results are returned as pandas DataFrame"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        assert isinstance(results, pd.DataFrame), "Results should be a pandas DataFrame"

    def test_grid_search_has_required_columns(self):
        """Test that DataFrame has all required columns"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        required_columns = ['mu', 'rho', 'Wq', 'Lq', 'feasible']
        for col in required_columns:
            assert col in results.columns, f"Missing required column: {col}"

    def test_grid_search_covers_full_range(self):
        """Test that grid search covers entire parameter space"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        mu_values = results['mu'].values
        assert min(mu_values) == pytest.approx(0.85, abs=0.01)
        assert max(mu_values) == pytest.approx(1.50, abs=0.01)

    def test_grid_search_is_reproducible(self):
        """Test that same seed produces same results"""
        mu_range = np.arange(0.85, 1.51, 0.05)

        results1 = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        results2 = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        pd.testing.assert_frame_equal(results1, results2)


class TestFeasibilityFiltering:
    """Test the feasibility constraint (0.70 <= rho <= 0.85)"""

    def test_feasibility_flag_exists(self):
        """Test that feasibility flag is present in results"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        assert 'feasible' in results.columns
        assert results['feasible'].dtype == bool

    def test_feasibility_constraint_applied_correctly(self):
        """Test that feasibility is determined by rho constraint"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        for idx, row in results.iterrows():
            expected_feasible = 0.70 <= row['rho'] <= 0.85
            assert row['feasible'] == expected_feasible, \
                f"Feasibility incorrect for mu={row['mu']}, rho={row['rho']}"

    def test_some_solutions_are_feasible(self):
        """Test that there exist feasible solutions"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        feasible_count = results['feasible'].sum()
        assert feasible_count > 0, "Should have at least one feasible solution"

    def test_some_solutions_are_infeasible(self):
        """Test that there exist infeasible solutions"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        infeasible_count = (~results['feasible']).sum()
        assert infeasible_count > 0, "Should have at least one infeasible solution"


class TestOptimalSelection:
    """Test the optimal solution selection"""

    def test_find_optimal_returns_result(self):
        """Test that find_optimal returns a valid result"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        assert optimal is not None
        assert isinstance(optimal, dict)

    def test_optimal_has_required_fields(self):
        """Test that optimal solution has all required fields"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        required_fields = ['mu', 'rho', 'Wq', 'Lq']
        for field in required_fields:
            assert field in optimal, f"Missing required field: {field}"

    def test_optimal_is_feasible(self):
        """Test that optimal solution satisfies constraints"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        assert 0.70 <= optimal['rho'] <= 0.85, \
            f"Optimal rho={optimal['rho']} violates constraints"

    def test_optimal_minimizes_wait_time(self):
        """Test that optimal has minimum Wq among feasible solutions"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        # Find all feasible solutions
        feasible = results[results['feasible']]
        min_wq = feasible['Wq'].min()

        assert optimal['Wq'] == min_wq, \
            f"Optimal Wq={optimal['Wq']} is not minimum {min_wq}"

    def test_optimal_is_in_search_space(self):
        """Test that optimal solution is within search bounds"""
        mu_range = np.arange(0.85, 1.51, 0.05)
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        assert 0.85 <= optimal['mu'] <= 1.50, \
            f"Optimal mu={optimal['mu']} outside search space"


class TestTheoreticalValidation:
    """Test that simulation results match theoretical expectations"""

    def test_theoretical_metrics_calculation(self):
        """Test theoretical M/M/1 formulas"""
        lambda_rate = 0.8
        mu_rate = 1.0

        theoretical = calculate_theoretical_metrics(lambda_rate, mu_rate)

        assert theoretical['rho'] == pytest.approx(0.8)
        assert theoretical['Wq'] == pytest.approx(4.0)  # rho / (mu - lambda) = 0.8 / 0.2
        assert theoretical['Lq'] == pytest.approx(3.2)  # lambda * Wq = 0.8 * 4.0

    def test_simulation_matches_theory(self):
        """Test that simulation results are within 50% of theory"""
        lambda_rate = 0.8
        mu_rate = 1.0

        sim = MM1Simulation(lambda_rate=lambda_rate, mu_rate=mu_rate,
                           duration=480, seed=42)
        sim_results = sim.run()

        theoretical = calculate_theoretical_metrics(lambda_rate, mu_rate)

        # Allow 50% tolerance for statistical variation in finite simulations
        # M/M/1 queues have high variance, especially for Wq
        assert abs(sim_results['rho'] - theoretical['rho']) / theoretical['rho'] < 0.50
        assert abs(sim_results['Wq'] - theoretical['Wq']) / theoretical['Wq'] < 0.50


class TestEdgeCases:
    """Test edge cases and error handling"""

    def test_empty_mu_range(self):
        """Test behavior with empty parameter range"""
        mu_range = np.array([])
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        assert len(results) == 0

    def test_single_point_grid(self):
        """Test grid search with single parameter value"""
        mu_range = np.array([1.0])
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        assert len(results) == 1
        assert results.iloc[0]['mu'] == 1.0

    def test_no_feasible_solutions(self):
        """Test when no solutions satisfy constraints"""
        # Use mu values that make rho too high
        mu_range = np.array([0.81, 0.82, 0.83])
        results = grid_search(
            lambda_rate=0.8,
            mu_range=mu_range,
            duration=480,
            seed=42
        )

        optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

        # Should return None or raise appropriate error
        assert optimal is None or len(optimal) == 0
