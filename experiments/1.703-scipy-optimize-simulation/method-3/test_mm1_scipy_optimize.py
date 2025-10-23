"""
Test suite for M/M/1 queue optimization using scipy.optimize (Method 3: Pure TDD)

Test Strategy (RED-GREEN-REFACTOR):
1. Test simulation component works (M/M/1 queue)
2. Test objective function (returns cost, applies penalty)
3. Test constraint handling (rho outside range -> penalty)
4. Test optimization runs successfully
5. Test optimal solution within bounds
6. Test convergence (success flag)
7. Test reproducibility (seed + initial guess)
"""

import pytest
import numpy as np
from mm1_scipy_optimize import (
    MM1Simulation,
    objective_function,
    optimize_service_rate,
)


class TestMM1Simulation:
    """Test the basic M/M/1 queue simulation component."""

    def test_simulation_runs(self):
        """Test that simulation executes without errors."""
        sim = MM1Simulation(
            lambda_rate=0.8,
            mu_rate=1.0,
            duration=100,
            seed=42
        )
        results = sim.run()

        assert results is not None
        assert isinstance(results, dict)

    def test_simulation_returns_required_metrics(self):
        """Test that simulation returns all required metrics."""
        sim = MM1Simulation(
            lambda_rate=0.8,
            mu_rate=1.0,
            duration=100,
            seed=42
        )
        results = sim.run()

        # Required metrics
        assert 'avg_waiting_time' in results
        assert 'utilization' in results
        assert 'avg_queue_length' in results
        assert 'customers_served' in results

    def test_simulation_metrics_are_numeric(self):
        """Test that all metrics are numeric values."""
        sim = MM1Simulation(
            lambda_rate=0.8,
            mu_rate=1.0,
            duration=100,
            seed=42
        )
        results = sim.run()

        assert isinstance(results['avg_waiting_time'], (int, float))
        assert isinstance(results['utilization'], (int, float))
        assert isinstance(results['avg_queue_length'], (int, float))
        assert isinstance(results['customers_served'], int)

    def test_simulation_positive_metrics(self):
        """Test that metrics have positive values."""
        sim = MM1Simulation(
            lambda_rate=0.8,
            mu_rate=1.0,
            duration=100,
            seed=42
        )
        results = sim.run()

        assert results['avg_waiting_time'] >= 0
        assert 0 <= results['utilization'] <= 1
        assert results['avg_queue_length'] >= 0
        assert results['customers_served'] > 0

    def test_simulation_utilization_calculation(self):
        """Test that utilization is approximately lambda/mu."""
        lambda_rate = 0.8
        mu_rate = 1.0
        expected_rho = lambda_rate / mu_rate

        sim = MM1Simulation(
            lambda_rate=lambda_rate,
            mu_rate=mu_rate,
            duration=480,
            seed=42
        )
        results = sim.run()

        # Allow 20% tolerance due to simulation variance
        assert abs(results['utilization'] - expected_rho) < 0.2

    def test_simulation_reproducibility(self):
        """Test that same seed produces same results."""
        lambda_rate = 0.8
        mu_rate = 1.0
        duration = 100
        seed = 42

        sim1 = MM1Simulation(lambda_rate, mu_rate, duration, seed)
        results1 = sim1.run()

        sim2 = MM1Simulation(lambda_rate, mu_rate, duration, seed)
        results2 = sim2.run()

        # With same seed, results should be identical
        assert results1['avg_waiting_time'] == results2['avg_waiting_time']
        assert results1['utilization'] == results2['utilization']
        assert results1['customers_served'] == results2['customers_served']

    def test_simulation_higher_service_rate_reduces_waiting(self):
        """Test that higher service rate reduces waiting time."""
        lambda_rate = 0.8
        duration = 480
        seed = 42

        # Lower service rate
        sim_low = MM1Simulation(lambda_rate, 0.9, duration, seed)
        results_low = sim_low.run()

        # Higher service rate
        sim_high = MM1Simulation(lambda_rate, 1.2, duration, seed + 1)
        results_high = sim_high.run()

        # Higher service rate should reduce waiting time
        assert results_high['avg_waiting_time'] < results_low['avg_waiting_time']


class TestObjectiveFunction:
    """Test the objective function for optimization."""

    def test_objective_function_returns_numeric(self):
        """Test that objective function returns a number."""
        cost = objective_function(
            mu=1.0,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        assert isinstance(cost, (int, float))
        assert not np.isnan(cost)
        assert not np.isinf(cost)

    def test_objective_function_feasible_solution(self):
        """Test objective function with feasible solution (0.70 <= rho <= 0.85)."""
        # mu = 1.0, lambda = 0.8 -> rho = 0.8 (feasible)
        cost = objective_function(
            mu=1.0,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # Should return actual waiting time (not penalty)
        # Waiting time should be reasonable (< 10 minutes for M/M/1)
        assert cost < 10.0
        assert cost >= 0

    def test_objective_function_infeasible_low_utilization(self):
        """Test objective function with rho < 0.70 (infeasible)."""
        # mu = 1.5, lambda = 0.8 -> rho = 0.533 (too low)
        cost = objective_function(
            mu=1.5,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # Should return large penalty
        assert cost >= 1000.0

    def test_objective_function_infeasible_high_utilization(self):
        """Test objective function with rho > 0.85 (infeasible)."""
        # mu = 0.9, lambda = 0.8 -> rho = 0.889 (too high)
        cost = objective_function(
            mu=0.9,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # Should return large penalty
        assert cost >= 1000.0

    def test_objective_function_boundary_low(self):
        """Test objective function at lower boundary (rho = 0.70)."""
        # mu = 0.8 / 0.70 = 1.142857..., lambda = 0.8 -> rho = 0.70
        mu_boundary = 0.8 / 0.70
        cost = objective_function(
            mu=mu_boundary,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # Should be feasible (no penalty)
        assert cost < 1000.0

    def test_objective_function_boundary_high(self):
        """Test objective function at upper boundary (rho = 0.85)."""
        # mu = 0.8 / 0.85 = 0.941176..., lambda = 0.8 -> rho = 0.85
        mu_boundary = 0.8 / 0.85
        cost = objective_function(
            mu=mu_boundary,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # Should be feasible (no penalty)
        assert cost < 1000.0

    def test_objective_function_reproducibility(self):
        """Test that objective function is reproducible with same inputs."""
        mu = 1.0
        lambda_rate = 0.8
        duration = 100
        seed = 42

        cost1 = objective_function(mu, lambda_rate, duration, seed)
        cost2 = objective_function(mu, lambda_rate, duration, seed)

        assert cost1 == cost2


class TestOptimization:
    """Test the full optimization process."""

    def test_optimization_runs(self):
        """Test that optimization executes without errors."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=100,
            seed=42
        )

        assert result is not None
        assert isinstance(result, dict)

    def test_optimization_returns_required_fields(self):
        """Test that optimization returns all required fields."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=100,
            seed=42
        )

        # Required fields
        assert 'optimal_mu' in result
        assert 'rho' in result
        assert 'avg_waiting_time' in result
        assert 'avg_queue_length' in result
        assert 'success' in result
        assert 'num_evaluations' in result
        assert 'num_iterations' in result
        assert 'message' in result

    def test_optimization_success_flag(self):
        """Test that optimization completes successfully."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        assert result['success'] is True

    def test_optimization_optimal_mu_within_bounds(self):
        """Test that optimal mu is within specified bounds."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        assert 0.85 <= result['optimal_mu'] <= 1.50

    def test_optimization_rho_within_target(self):
        """Test that optimal solution has utilization within target range."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Target: 0.70 <= rho <= 0.85
        assert 0.70 <= result['rho'] <= 0.85

    def test_optimization_fewer_evaluations_than_grid_search(self):
        """Test that optimization is more efficient than grid search."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Grid search from 1.702 used 21 evaluations
        assert result['num_evaluations'] < 21

    def test_optimization_similar_to_grid_search_result(self):
        """Test that result is similar to grid search optimal (mu ~= 1.10)."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Grid search from 1.702 found optimal mu = 1.10
        # Allow 0.10 tolerance
        assert abs(result['optimal_mu'] - 1.10) < 0.10

    def test_optimization_reproducibility(self):
        """Test that same parameters produce same result."""
        params = {
            'lambda_rate': 0.8,
            'initial_mu': 1.10,
            'bounds': (0.85, 1.50),
            'duration': 480,
            'seed': 42
        }

        result1 = optimize_service_rate(**params)
        result2 = optimize_service_rate(**params)

        # Same seed and initial guess should give same result
        assert result1['optimal_mu'] == result2['optimal_mu']
        assert result1['avg_waiting_time'] == result2['avg_waiting_time']
        assert result1['num_evaluations'] == result2['num_evaluations']

    def test_optimization_positive_metrics(self):
        """Test that all metrics are positive."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        assert result['optimal_mu'] > 0
        assert result['rho'] > 0
        assert result['avg_waiting_time'] >= 0
        assert result['avg_queue_length'] >= 0
        assert result['num_evaluations'] > 0
        assert result['num_iterations'] >= 0

    def test_optimization_with_different_initial_guess(self):
        """Test optimization converges from different starting points."""
        # Start from feasible region (lower end)
        result_low = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.00,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Start from feasible region (higher end)
        result_high = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.20,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Both should succeed and meet constraints
        # (Starting from feasible region increases chance of success)
        assert result_low['success'] is True
        assert result_high['success'] is True
        assert 0.70 <= result_low['rho'] <= 0.85
        assert 0.70 <= result_high['rho'] <= 0.85


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_objective_function_at_lower_bound(self):
        """Test objective function at lower bound of search space."""
        cost = objective_function(
            mu=0.85,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # rho = 0.8 / 0.85 = 0.941 (> 0.85, infeasible)
        assert cost >= 1000.0

    def test_objective_function_at_upper_bound(self):
        """Test objective function at upper bound of search space."""
        cost = objective_function(
            mu=1.50,
            lambda_rate=0.8,
            duration=100,
            seed=42
        )

        # rho = 0.8 / 1.50 = 0.533 (< 0.70, infeasible)
        assert cost >= 1000.0

    def test_optimization_validates_bounds(self):
        """Test that optimization respects bounds."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=100,
            seed=42
        )

        # Optimal mu must be within bounds
        assert 0.85 <= result['optimal_mu'] <= 1.50


class TestIntegration:
    """Integration tests for the complete system."""

    def test_full_optimization_workflow(self):
        """Test complete optimization workflow from start to finish."""
        # Run optimization
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # Verify all aspects
        assert result['success'] is True
        assert 0.85 <= result['optimal_mu'] <= 1.50
        assert 0.70 <= result['rho'] <= 0.85
        assert result['avg_waiting_time'] >= 0
        assert result['num_evaluations'] < 21
        assert isinstance(result['message'], str)

    def test_acceptance_criteria(self):
        """Test acceptance criteria from specification."""
        result = optimize_service_rate(
            lambda_rate=0.8,
            initial_mu=1.10,
            bounds=(0.85, 1.50),
            duration=480,
            seed=42
        )

        # From TASK_SPECIFICATION.md acceptance test
        assert result['success'] is True
        assert 0.85 <= result['optimal_mu'] <= 1.50
        assert 0.70 <= result['rho'] <= 0.85
        assert result['num_evaluations'] < 21  # More efficient than grid search
        assert abs(result['optimal_mu'] - 1.10) < 0.10  # Similar to grid search
