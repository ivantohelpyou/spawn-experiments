"""
Strategic tests for scipy.optimize + M/M/1 simulation integration.

Method 4 (Adaptive TDD) - Focus on HIGH RISK areas:
- scipy.optimize integration (convergence, bounds, constraints)
- Objective function correctness (penalty logic, simulation coupling)
- Constraint validation (rho in [0.70, 0.85])
- Stochastic objective (reproducibility with seed)

SKIP LOW RISK:
- Basic simulation mechanics (proven in 1.700)
- scipy library internals (mature library)
"""

import pytest
import numpy as np
from mm1_scipy_optimize import (
    objective_function,
    optimize_service_rate,
    MM1Simulation,
    validate_constraints
)


# ============================================================================
# HIGH RISK: Objective Function Correctness
# ============================================================================

def test_objective_function_returns_penalty_when_rho_too_high():
    """Test penalty when utilization > 0.85 (infeasible)."""
    mu = 0.90  # rho = 0.8/0.9 = 0.889 > 0.85
    cost = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    assert cost >= 1000.0, "Should return large penalty for rho > 0.85"


def test_objective_function_returns_penalty_when_rho_too_low():
    """Test penalty when utilization < 0.70 (infeasible)."""
    mu = 1.20  # rho = 0.8/1.2 = 0.667 < 0.70
    cost = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    assert cost >= 1000.0, "Should return large penalty for rho < 0.70"


def test_objective_function_returns_valid_wait_time_for_feasible_rho():
    """Test that feasible rho returns actual wait time (not penalty)."""
    mu = 1.10  # rho = 0.8/1.1 = 0.727 (in [0.70, 0.85])
    cost = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    assert 0 < cost < 10, f"Should return realistic wait time, got {cost}"


def test_objective_function_reproducibility_with_seed():
    """Test that same seed produces same result (stochastic reproducibility)."""
    mu = 1.10
    cost1 = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    cost2 = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    assert cost1 == cost2, "Same seed should produce identical results"


def test_objective_function_different_seed_gives_different_result():
    """Test that different seeds produce different results (stochasticity)."""
    mu = 1.10
    cost1 = objective_function(mu, lambda_rate=0.8, duration=480, seed=42)
    cost2 = objective_function(mu, lambda_rate=0.8, duration=480, seed=99)
    # Allow small difference, but should be distinct
    assert abs(cost1 - cost2) > 0.01 or cost1 != cost2, \
        "Different seeds should produce different results (within stochastic variation)"


# ============================================================================
# HIGH RISK: Constraint Validation Logic
# ============================================================================

def test_validate_constraints_accepts_boundary_rho_70():
    """Test that rho = 0.70 is accepted (boundary case)."""
    assert validate_constraints(rho=0.70) is True


def test_validate_constraints_accepts_boundary_rho_85():
    """Test that rho = 0.85 is accepted (boundary case)."""
    assert validate_constraints(rho=0.85) is True


def test_validate_constraints_accepts_mid_range_rho():
    """Test that mid-range rho is accepted."""
    assert validate_constraints(rho=0.77) is True


def test_validate_constraints_rejects_rho_below_70():
    """Test that rho < 0.70 is rejected."""
    assert validate_constraints(rho=0.69) is False


def test_validate_constraints_rejects_rho_above_85():
    """Test that rho > 0.85 is rejected."""
    assert validate_constraints(rho=0.86) is False


# ============================================================================
# HIGH RISK: scipy.optimize Integration
# ============================================================================

def test_optimize_service_rate_converges_successfully():
    """Test that optimization converges to a valid solution."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    assert result['success'] is True, "Optimization should converge successfully"


def test_optimize_service_rate_respects_bounds():
    """Test that optimal mu stays within specified bounds."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    optimal_mu = result['optimal_mu']
    assert 0.85 <= optimal_mu <= 1.50, f"Optimal mu {optimal_mu} outside bounds [0.85, 1.50]"


def test_optimize_service_rate_satisfies_rho_constraints():
    """Test that optimal solution satisfies rho constraints."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    rho = result['rho']
    assert 0.70 <= rho <= 0.85, f"Optimal rho {rho} outside target [0.70, 0.85]"


def test_optimize_service_rate_uses_reasonable_num_evaluations():
    """Test that optimization converges in reasonable number of evaluations."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    num_evals = result['num_evaluations']
    # Nelder-Mead explores adaptively, may use more than grid search for complex objective
    # But should converge in reasonable time (< 50 iterations for simple 1D problem)
    assert num_evals < 50, f"Should converge in reasonable iterations, got {num_evals}"


def test_optimize_service_rate_reproducibility():
    """Test that same inputs produce same optimization result."""
    result1 = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    result2 = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    assert result1['optimal_mu'] == result2['optimal_mu'], \
        "Same inputs should produce identical optimization results"


# ============================================================================
# HIGH RISK: Optimization Convergence Quality
# ============================================================================

def test_optimize_service_rate_finds_solution_near_grid_search_optimal():
    """Test that scipy.optimize finds solution similar to 1.702 grid search (mu ~ 1.10)."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    optimal_mu = result['optimal_mu']
    grid_search_optimal = 1.10
    difference = abs(optimal_mu - grid_search_optimal)
    assert difference < 0.10, \
        f"Optimal mu {optimal_mu} should be close to grid search optimal {grid_search_optimal}"


def test_optimize_service_rate_returns_complete_result_dict():
    """Test that result contains all expected fields."""
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )
    required_fields = [
        'optimal_mu', 'rho', 'avg_waiting_time', 'avg_queue_length',
        'num_evaluations', 'num_iterations', 'success', 'message'
    ]
    for field in required_fields:
        assert field in result, f"Result should contain '{field}'"


# ============================================================================
# MEDIUM RISK: Simulation Integration (Quick Smoke Test)
# ============================================================================

def test_mm1_simulation_runs_without_error():
    """Smoke test: Verify simulation runs without crashing."""
    sim = MM1Simulation(lambda_rate=0.8, mu=1.10, duration=480, seed=42)
    stats = sim.run()
    assert 'avg_waiting_time' in stats
    assert 'utilization' in stats


def test_mm1_simulation_statistics_are_reasonable():
    """Smoke test: Verify simulation produces reasonable statistics."""
    sim = MM1Simulation(lambda_rate=0.8, mu=1.10, duration=480, seed=42)
    stats = sim.run()
    assert 0 < stats['avg_waiting_time'] < 100, "Wait time should be reasonable"
    assert 0 < stats['utilization'] < 1, "Utilization should be in (0, 1)"
