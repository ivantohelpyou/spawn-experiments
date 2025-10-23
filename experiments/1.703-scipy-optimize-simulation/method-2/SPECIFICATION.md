# SPECIFICATION.md - scipy.optimize M/M/1 Queue Optimization

## Document Information

**Project**: Experiment 1.703 - scipy.optimize + Simulation Integration
**Method**: Method 2 (Specification-Driven)
**Date**: 2025-10-22
**Version**: 1.0

## 1. Overview

### 1.1 Purpose

This specification defines the complete architecture and design for integrating scipy.optimize (Nelder-Mead algorithm) with a discrete event simulation (M/M/1 queue) to solve a constrained optimization problem. The system finds the optimal service rate that minimizes customer waiting time while maintaining target server utilization.

### 1.2 Problem Statement

**Objective**: Minimize average customer waiting time in M/M/1 queue
**Decision Variable**: Service rate μ (customers/minute)
**Constraints**: Server utilization ρ must be in range [0.70, 0.85]
**Fixed Parameters**:
- Arrival rate: λ = 0.8 customers/minute
- Simulation duration: 480 minutes (8-hour shift)
- Random seed: 42 (reproducibility)

**Mathematical Formulation**:
```
minimize: W(μ) = average waiting time from simulation
subject to: 0.70 ≤ ρ ≤ 0.85
           0.85 ≤ μ ≤ 1.50
where: ρ = λ/μ
```

### 1.3 Key Characteristics

- **Black-box optimization**: No gradient information available
- **Stochastic objective**: Simulation introduces randomness
- **Constrained optimization**: Utilization bounds via penalty method
- **Derivative-free**: Nelder-Mead simplex algorithm
- **Reproducible**: Fixed seed ensures deterministic behavior

## 2. Architecture Design

### 2.1 System Components

```
┌─────────────────────────────────────────────────┐
│         Main Optimization Controller             │
│         optimize_service_rate()                  │
└──────────────┬──────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────┐
│      scipy.optimize.minimize (Nelder-Mead)       │
│      - Initial guess: μ₀ = 1.10                  │
│      - Bounds: [0.85, 1.50]                      │
│      - Options: maxiter=50, xatol=0.01           │
└──────────────┬──────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────┐
│         Objective Function Wrapper               │
│         objective_function(mu, λ, dur, seed)     │
│         - Validates constraints                  │
│         - Returns cost or penalty                │
└──────────────┬──────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────┐
│         M/M/1 Queue Simulation                   │
│         MM1Simulation class                      │
│         - salabim DES engine                     │
│         - Statistics collection                  │
└─────────────────────────────────────────────────┘
```

### 2.2 Component Responsibilities

**Component 1: MM1Simulation**
- Purpose: Encapsulate discrete event simulation logic
- Responsibilities:
  - Initialize salabim environment with fixed seed
  - Define Customer and Server components
  - Run simulation for specified duration
  - Collect statistics: waiting time, utilization, queue length
- Dependencies: salabim, random (via seed)
- Output: Statistics dictionary

**Component 2: objective_function**
- Purpose: Bridge between scipy.optimize and simulation
- Responsibilities:
  - Accept optimization variable μ as input
  - Calculate utilization ρ = λ/μ
  - Check constraint feasibility (0.70 ≤ ρ ≤ 0.85)
  - Run simulation if feasible
  - Return objective value or penalty
- Dependencies: MM1Simulation
- Output: Float (cost or penalty)

**Component 3: optimize_service_rate**
- Purpose: Configure and execute scipy.optimize
- Responsibilities:
  - Setup optimization parameters (initial guess, bounds, options)
  - Call scipy.optimize.minimize with Nelder-Mead
  - Extract and format results
  - Run final verification simulation
- Dependencies: scipy.optimize, objective_function
- Output: Results dictionary

**Component 4: Main Controller**
- Purpose: Execute optimization and display results
- Responsibilities:
  - Invoke optimize_service_rate()
  - Format and print comprehensive results
  - Calculate efficiency metrics vs grid search
- Dependencies: optimize_service_rate
- Output: Console output

### 2.3 Data Flow

```
Input Parameters (λ, duration, seed, bounds)
    ↓
Initialize optimization with μ₀ = 1.10
    ↓
Nelder-Mead generates candidate μ
    ↓
objective_function(μ) evaluates:
    1. Calculate ρ = λ/μ
    2. Check if 0.70 ≤ ρ ≤ 0.85
    3. If feasible: Run simulation → return W(μ)
    4. If infeasible: Return penalty (1000.0)
    ↓
Nelder-Mead updates simplex
    ↓
Repeat until convergence
    ↓
Extract optimal μ*, run final simulation
    ↓
Output results with statistics
```

## 3. API Design

### 3.1 MM1Simulation Class

```python
class MM1Simulation:
    """
    M/M/1 queue simulation using salabim.

    Attributes:
        lambda_rate (float): Arrival rate (customers/minute)
        mu_rate (float): Service rate (customers/minute)
        duration (float): Simulation duration (minutes)
        seed (int): Random seed for reproducibility

    Methods:
        run() -> dict: Execute simulation and return statistics
    """

    def __init__(self, lambda_rate, mu_rate, duration, seed):
        """
        Initialize simulation parameters.

        Args:
            lambda_rate (float): Arrival rate (λ > 0)
            mu_rate (float): Service rate (μ > λ for stability)
            duration (float): Simulation time (minutes > 0)
            seed (int): Random seed (for reproducibility)

        Raises:
            ValueError: If mu_rate <= lambda_rate (unstable queue)
            ValueError: If any rate or duration is non-positive
        """
        pass

    def run(self) -> dict:
        """
        Execute discrete event simulation.

        Returns:
            dict: {
                'avg_waiting_time': float,  # Average wait time (minutes)
                'avg_queue_length': float,  # Average queue length
                'utilization': float,        # Server utilization (ρ)
                'customers_served': int      # Total customers processed
            }

        Process:
            1. Initialize salabim environment with seed
            2. Create Customer generator (exponential arrivals)
            3. Create Server component (exponential service)
            4. Run for specified duration
            5. Collect and return statistics
        """
        pass
```

### 3.2 Objective Function

```python
def objective_function(mu, lambda_rate, duration, seed):
    """
    Objective function for scipy.optimize.

    This function evaluates the cost of a given service rate by running
    a simulation and checking constraint feasibility.

    Args:
        mu (float or array): Service rate (optimization variable)
        lambda_rate (float): Arrival rate (fixed parameter)
        duration (float): Simulation duration (fixed parameter)
        seed (int): Random seed (fixed parameter)

    Returns:
        float: Objective value (lower is better)
            - If feasible (0.70 ≤ ρ ≤ 0.85): average waiting time
            - If infeasible: large penalty (1000.0)

    Constraint Handling (Penalty Method):
        - Calculate ρ = λ/μ
        - If ρ < 0.70: return 1000.0 (penalty for underutilization)
        - If ρ > 0.85: return 1000.0 (penalty for overutilization)
        - If 0.70 ≤ ρ ≤ 0.85: run simulation, return waiting time

    Notes:
        - scipy.optimize may pass μ as 1D array → extract scalar
        - Penalty must be larger than any feasible waiting time
        - Same seed ensures reproducibility for same μ
    """
    pass
```

### 3.3 Optimization Controller

```python
def optimize_service_rate(lambda_rate, initial_mu, bounds, duration, seed):
    """
    Execute scipy.optimize to find optimal service rate.

    Args:
        lambda_rate (float): Arrival rate (customers/minute)
        initial_mu (float): Initial guess for service rate
        bounds (tuple): (min_mu, max_mu) bounds for μ
        duration (float): Simulation duration (minutes)
        seed (int): Random seed for reproducibility

    Returns:
        dict: {
            'success': bool,              # Optimization success flag
            'optimal_mu': float,          # Optimal service rate
            'rho': float,                 # Optimal utilization
            'avg_waiting_time': float,    # Waiting time at optimal
            'avg_queue_length': float,    # Queue length at optimal
            'num_evaluations': int,       # Function evaluations
            'num_iterations': int,        # Optimizer iterations
            'message': str                # Convergence message
        }

    Process:
        1. Setup scipy.optimize.minimize with:
           - method='Nelder-Mead'
           - x0=[initial_mu]
           - bounds=[(min_mu, max_mu)]
           - options={'maxiter': 50, 'xatol': 0.01}
        2. Pass objective_function with fixed args
        3. Extract optimal μ* from result
        4. Run final simulation at μ* to get detailed statistics
        5. Format and return results dictionary

    Notes:
        - Nelder-Mead may not strictly respect bounds → post-check
        - xatol=0.01 means convergence when Δμ < 0.01
        - maxiter=50 is sufficient for this problem size
    """
    pass
```

## 4. Constraint Handling Strategy

### 4.1 Penalty Method

**Approach**: Exterior penalty function (hard constraints)

**Rationale**:
- scipy.optimize.minimize with method='Nelder-Mead' does not natively support constraints
- Penalty method is simple and effective for bounded constraints
- Large penalty (1000.0) >> any feasible waiting time (<10 minutes)

**Implementation**:
```python
def objective_function(mu, lambda_rate, duration, seed):
    mu_scalar = mu[0] if hasattr(mu, '__len__') else mu
    rho = lambda_rate / mu_scalar

    # Hard constraint check
    if rho < 0.70 or rho > 0.85:
        return 1000.0  # Penalty (infeasible region)

    # Feasible region: run simulation
    sim = MM1Simulation(lambda_rate, mu_scalar, duration, seed)
    results = sim.run()
    return results['avg_waiting_time']
```

**Penalty Value Selection**:
- Theoretical max waiting time at ρ=0.85: ~5-6 minutes
- Penalty = 1000.0 is 200x larger → strong deterrent
- Ensures optimizer stays in feasible region after initial exploration

### 4.2 Bounds Enforcement

**Primary Bounds**: scipy.optimize bounds parameter
- bounds=[(0.85, 1.50)] for service rate μ

**Secondary Check**: Validate result post-optimization
```python
if not (0.85 <= optimal_mu <= 1.50):
    warnings.warn("Optimal μ outside bounds (optimizer issue)")
```

## 5. Convergence Criteria

### 5.1 scipy.optimize Parameters

**Primary Control**: options dictionary
```python
options = {
    'maxiter': 50,      # Maximum iterations (function evaluations)
    'xatol': 0.01,      # Absolute tolerance in μ (convergence)
    'fatol': 0.01,      # Absolute tolerance in objective
    'disp': False       # Suppress convergence messages during run
}
```

**Convergence Definition**:
- Nelder-Mead converges when simplex size < xatol
- Or when change in objective < fatol
- Or when maxiter reached (non-convergence)

### 5.2 Expected Behavior

**Typical Convergence**:
- Initial guess: μ₀ = 1.10 (feasible, ρ = 0.727)
- Expected evaluations: 10-15 simulations
- Expected iterations: 6-10 Nelder-Mead iterations
- Convergence time: 5-10 seconds (depending on simulation speed)

**Success Criteria**:
- result.success == True
- 0.70 ≤ ρ ≤ 0.85 (feasible solution)
- 0.85 ≤ μ ≤ 1.50 (within bounds)
- num_evaluations < 21 (more efficient than grid search)

## 6. Error Handling Strategy

### 6.1 Input Validation

**MM1Simulation Constructor**:
```python
if lambda_rate <= 0:
    raise ValueError(f"Arrival rate must be positive, got {lambda_rate}")

if mu_rate <= 0:
    raise ValueError(f"Service rate must be positive, got {mu_rate}")

if mu_rate <= lambda_rate:
    raise ValueError(
        f"Unstable queue: μ ({mu_rate}) must be > λ ({lambda_rate})"
    )

if duration <= 0:
    raise ValueError(f"Duration must be positive, got {duration}")
```

**optimize_service_rate**:
```python
if initial_mu < bounds[0] or initial_mu > bounds[1]:
    raise ValueError(
        f"Initial guess {initial_mu} outside bounds {bounds}"
    )

if lambda_rate >= bounds[0]:
    raise ValueError(
        f"Lower bound {bounds[0]} too low, must be > λ ({lambda_rate})"
    )
```

### 6.2 Runtime Error Handling

**Simulation Failures**:
```python
try:
    sim = MM1Simulation(lambda_rate, mu_scalar, duration, seed)
    results = sim.run()
except Exception as e:
    # Log error and return large penalty
    print(f"Simulation error at μ={mu_scalar}: {e}")
    return 1000.0
```

**Optimization Failures**:
```python
if not result.success:
    print(f"Warning: Optimization did not converge")
    print(f"Message: {result.message}")
    # Still extract best result found
```

### 6.3 Edge Cases

**Case 1: Optimizer hits boundary**
- If optimal μ = 0.85 or μ = 1.50: boundary solution
- Check if this is truly optimal or optimizer got stuck

**Case 2: Infeasible initial guess**
- If μ₀ gives ρ outside [0.70, 0.85]: penalty on first eval
- Nelder-Mead should explore and find feasible region

**Case 3: All candidates infeasible**
- Unlikely with bounds [0.85, 1.50] and λ = 0.8
- Would result in all evaluations returning 1000.0
- Check result.fun == 1000.0 to detect this

## 7. Statistics Collection

### 7.1 Simulation Statistics

**Required Metrics** (from salabim):
```python
statistics = {
    'avg_waiting_time': queue.length_of_stay.mean(),  # Primary objective
    'avg_queue_length': queue.length.mean(),          # Secondary metric
    'utilization': server.claimed_time() / duration,   # Constraint check
    'customers_served': customer_count                 # Validation metric
}
```

**Calculation Details**:
- waiting_time: Time in queue (excludes service time)
- queue_length: Average number waiting (Little's Law: L = λW)
- utilization: Fraction of time server is busy (ρ = λ/μ theoretical)
- customers_served: Total arrivals processed (validation: ~λ × duration)

### 7.2 Optimization Statistics

**Tracking Metrics**:
```python
optimization_results = {
    'num_evaluations': result.nfev,      # Function evaluations
    'num_iterations': result.nit,        # Nelder-Mead iterations
    'success': result.success,           # Convergence flag
    'message': result.message,           # Convergence message
    'final_simplex_size': result.final_simplex[0].shape  # Simplex info
}
```

## 8. Testing Strategy

### 8.1 Unit Tests (Optional for Method 2)

**Test 1: Simulation Basic Functionality**
```python
def test_mm1_simulation_runs():
    sim = MM1Simulation(lambda_rate=0.8, mu_rate=1.0, duration=100, seed=42)
    results = sim.run()
    assert 'avg_waiting_time' in results
    assert results['avg_waiting_time'] > 0
```

**Test 2: Objective Function Penalty**
```python
def test_objective_penalty_for_infeasible():
    # ρ = 0.8/0.9 = 0.889 > 0.85 → infeasible
    cost = objective_function(mu=0.9, lambda_rate=0.8, duration=100, seed=42)
    assert cost == 1000.0
```

**Test 3: Optimization Convergence**
```python
def test_optimization_converges():
    result = optimize_service_rate(
        lambda_rate=0.8, initial_mu=1.10, bounds=(0.85, 1.50),
        duration=480, seed=42
    )
    assert result['success'] == True
    assert 0.70 <= result['rho'] <= 0.85
```

### 8.2 Integration Testing

**End-to-End Validation**:
1. Run full optimization with fixed parameters
2. Verify optimal μ is close to grid search result (1.10 ± 0.10)
3. Verify fewer evaluations than grid search (< 21)
4. Verify reproducibility: Same input → same output

## 9. Performance Considerations

### 9.1 Computational Complexity

**Single Simulation**:
- Time: O(n) where n = number of events
- Events ≈ λ × duration = 0.8 × 480 = 384 arrivals
- Runtime: ~0.1-0.5 seconds per simulation

**Total Optimization**:
- Evaluations: ~10-15 (Nelder-Mead adaptive)
- Total time: 1.5-7.5 seconds (vs grid search: 21 × 0.3s = 6.3s)
- Efficiency: ~43% fewer simulations

### 9.2 Memory Usage

**Salabim Environment**:
- Each simulation creates independent environment
- Garbage collected after run() completes
- Peak memory: <50 MB per simulation

**Optimization State**:
- Nelder-Mead simplex: (n+1) points where n=1 (2 points)
- History tracking: minimal (only best result stored)
- Total memory: <100 MB

## 10. Output Format Specification

### 10.1 Console Output

```
=== scipy.optimize Optimization Results ===
Algorithm: Nelder-Mead (derivative-free)
Fixed Parameters: λ=0.80 customers/min, Duration=480 min, Seed=42
Initial Guess: μ₀ = 1.10 customers/min
Search Bounds: μ ∈ [0.85, 1.50]
Target Utilization: ρ ∈ [0.70, 0.85]

--- Optimization Result ---
Optimal Service Rate (μ*): 1.10 customers/min
Server Utilization (ρ): 0.727 (72.7%)
Average Waiting Time: 1.55 minutes
Average Queue Length: 1.17 customers
Customers Served: 384

--- Convergence Statistics ---
Function Evaluations: 12
Nelder-Mead Iterations: 8
Success: True
Message: Optimization terminated successfully
Convergence Tolerance: xatol=0.01, fatol=0.01

--- Efficiency Comparison ---
Grid Search (1.702): 21 evaluations
scipy.optimize (1.703): 12 evaluations
Efficiency Gain: 43% fewer simulations

--- Validation ---
Optimal μ within bounds: ✓ (0.85 ≤ 1.10 ≤ 1.50)
Utilization within target: ✓ (0.70 ≤ 0.727 ≤ 0.85)
Similar to grid search: ✓ (|1.10 - 1.10| < 0.10)
```

### 10.2 Return Value Structure

```python
{
    'success': True,
    'optimal_mu': 1.10,
    'rho': 0.727,
    'avg_waiting_time': 1.55,
    'avg_queue_length': 1.17,
    'customers_served': 384,
    'num_evaluations': 12,
    'num_iterations': 8,
    'message': 'Optimization terminated successfully',
    'efficiency_gain_pct': 43
}
```

## 11. Implementation Plan

### 11.1 Implementation Order

**Phase 1: Simulation Core**
1. Implement MM1Simulation.__init__ with validation
2. Implement MM1Simulation.run() with salabim
3. Verify simulation produces reasonable statistics

**Phase 2: Optimization Interface**
4. Implement objective_function with penalty method
5. Test penalty application for infeasible points
6. Test objective returns waiting time for feasible points

**Phase 3: Optimization Controller**
7. Implement optimize_service_rate with scipy.optimize.minimize
8. Configure Nelder-Mead parameters (initial guess, bounds, options)
9. Extract and format results

**Phase 4: Integration**
10. Implement main() function
11. Format comprehensive output
12. Add efficiency comparison vs grid search

### 11.2 Implementation Guidelines

**Code Style**:
- Follow PEP 8 conventions
- Type hints for function signatures
- Docstrings for all public methods
- Clear variable names (lambda_rate not l, mu_rate not m)

**Modularity**:
- Each component in separate function/class
- No global state (pass parameters explicitly)
- Independent simulation runs (seed controlled)

**Reproducibility**:
- Fixed seed (42) for all simulations
- Same initial guess (1.10) for deterministic behavior
- Document random number usage

## 12. Dependencies

### 12.1 Required Libraries

```python
# Core simulation
import salabim as sim  # v25.0+ (discrete event simulation)

# Optimization
from scipy.optimize import minimize  # v1.7+ (Nelder-Mead)

# Analysis (optional)
import pandas as pd  # v1.3+ (results formatting)
import numpy as np   # v1.20+ (numerical operations)
```

### 12.2 Installation

```bash
uv pip install salabim scipy pandas numpy
```

## 13. Validation and Acceptance

### 13.1 Validation Criteria

**Functional Validation**:
- [ ] Optimization completes without errors
- [ ] Optimal μ is within bounds [0.85, 1.50]
- [ ] Optimal ρ is within target [0.70, 0.85]
- [ ] Fewer evaluations than grid search (< 21)

**Accuracy Validation**:
- [ ] Optimal μ is close to grid search result (1.10 ± 0.10)
- [ ] Utilization matches theoretical ρ = λ/μ (within 5%)
- [ ] Waiting time is reasonable (1-3 minutes range)

**Reproducibility Validation**:
- [ ] Same inputs produce identical outputs
- [ ] Fixed seed ensures deterministic simulation
- [ ] Optimization converges to same solution

### 13.2 Acceptance Test

```python
def acceptance_test():
    """
    Minimum viable implementation test.
    """
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )

    # Assertions
    assert result['success'] == True, "Optimization must succeed"
    assert 0.85 <= result['optimal_mu'] <= 1.50, "μ must be in bounds"
    assert 0.70 <= result['rho'] <= 0.85, "ρ must be in target"
    assert result['num_evaluations'] < 21, "Must be more efficient than grid"
    assert abs(result['optimal_mu'] - 1.10) < 0.10, "Must match grid search"

    print("✓ All acceptance criteria met")
```

## 14. Known Limitations

### 14.1 Simulation Limitations

- **Warm-up period**: No explicit warm-up (transient effects included)
- **Sample size**: Single replication (stochastic noise not averaged)
- **Random seed**: Fixed seed reduces variance but limits statistical inference

### 14.2 Optimization Limitations

- **Local optimum**: Nelder-Mead is local optimizer (may miss global)
- **Stochastic objective**: Simulation noise may affect convergence
- **Penalty method**: Sharp discontinuity at constraint boundary

### 14.3 Mitigations

- Single-server queue has unimodal objective (local = global)
- Fixed seed reduces stochastic noise significantly
- Initial guess μ₀=1.10 is in feasible region (good starting point)

## 15. Future Enhancements (Out of Scope)

- Multi-replication with confidence intervals
- Global optimization (basin-hopping, differential evolution)
- Gradient-free optimization with smoothing (COBYLA)
- Multi-objective optimization (waiting time + utilization)
- Visualization of convergence trajectory
- Warm-up period implementation
- Real-time optimization dashboard

## 16. References

### 16.1 Theoretical Background

- Queueing Theory: M/M/1 model (Poisson arrivals, exponential service)
- Optimization: Nelder-Mead simplex algorithm (derivative-free)
- Constraint Handling: Penalty method (exterior penalty function)

### 16.2 Library Documentation

- salabim: https://www.salabim.org/
- scipy.optimize: https://docs.scipy.org/doc/scipy/reference/optimize.html
- Nelder-Mead: https://en.wikipedia.org/wiki/Nelder%E2%80%93Mead_method

## 17. Specification Sign-Off

**Completeness Checklist**:
- [x] Architecture design documented
- [x] API signatures defined with types and docstrings
- [x] Constraint handling strategy specified
- [x] Convergence criteria established
- [x] Error handling strategy defined
- [x] Data flow and component interaction clear
- [x] Output format specified
- [x] Testing strategy outlined
- [x] Implementation plan provided
- [x] Dependencies listed
- [x] Validation criteria defined

**Ready for Implementation**: YES

This specification provides complete design guidance for implementing scipy.optimize integration with M/M/1 queue simulation. Implementation should follow this specification without modification.

---
**End of Specification**
