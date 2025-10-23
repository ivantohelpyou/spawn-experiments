# Experiment 1.703: scipy.optimize + Simulation Integration

## Experiment Overview

**Experiment Number**: 1.703
**Domain**: 1.7XX - Simulation & Optimization
**Libraries**: salabim (DES) + scipy.optimize (optimization) + pandas (analysis)
**Builds On**: 1.700 (Basic M/M/1), 1.702 (Grid Search)
**Applications**: Black-box optimization, derivative-free optimization, scientific computing with simulation

## Task Description

Build an optimizer using scipy.optimize (Nelder-Mead algorithm) that finds optimal parameters for an M/M/1 queue simulation to minimize average customer waiting time while maintaining target server utilization.

**Problem**: Same as 1.702, but using scipy.optimize instead of exhaustive grid search.
- Find optimal service rate (μ) that minimizes customer wait time
- Keep server utilization between 70-85%
- Use derivative-free optimization (no gradients needed)

**Key Difference from 1.702**:
- 1.702: Exhaustive grid search (21 points tested)
- 1.703: Smart optimization (fewer simulations, algorithm-guided)

## Core Requirements

### 1. Simulation Component (from 1.700)

Reuse or reimplement basic M/M/1 queue with:
- Configurable arrival rate (λ) and service rate (μ)
- Statistics collection (waiting time, utilization, queue length)
- Random seed for reproducibility

### 2. Optimization Setup

**Algorithm**: scipy.optimize.minimize with Nelder-Mead method
- **Reason**: Derivative-free (simulation has no gradient)
- **Input**: Initial guess for μ
- **Objective**: Minimize average waiting time
- **Constraint**: 0.70 ≤ ρ ≤ 0.85 (via penalty method or constraint handling)

**Fixed Parameters**:
- Arrival rate: λ = 0.8 customers/minute (business demand, can't change)
- Simulation duration: 480 minutes (8 hours)
- Random seed: 42 (for reproducibility per simulation)

**Search Space**:
- Service rate μ: bounds [0.85, 1.50] customers/minute
- Initial guess: μ₀ = 1.10 (middle of feasible region)

### 3. Objective Function

**Function signature**:
```python
def objective(mu, lambda_rate, duration, seed):
    """
    Objective function for optimization.

    Parameters:
    - mu: service rate (optimization variable)
    - lambda_rate: arrival rate (fixed)
    - duration: simulation duration (fixed)
    - seed: random seed (fixed)

    Returns:
    - cost: average waiting time (to minimize)
            OR large penalty if infeasible (ρ outside [0.70, 0.85])
    """
```

**Constraint Handling** (penalty method):
- If ρ < 0.70 or ρ > 0.85: return large penalty (e.g., 1000.0)
- Else: return actual average waiting time from simulation

### 4. Optimization Execution

**scipy.optimize.minimize configuration**:
```python
from scipy.optimize import minimize

result = minimize(
    fun=objective,
    x0=[1.10],  # initial guess
    args=(lambda_rate, duration, seed),
    method='Nelder-Mead',
    bounds=[(0.85, 1.50)],
    options={'maxiter': 50, 'xatol': 0.01}
)
```

**Expected behavior**:
- Start with μ₀ = 1.10
- Nelder-Mead explores nearby values
- Converges to optimal μ (should be similar to 1.702 grid search result)
- Fewer simulations than grid search (adaptive sampling)

### 5. Results Analysis

**Output Summary**:
```
=== scipy.optimize Optimization Results ===
Algorithm: Nelder-Mead (derivative-free)
Initial Guess: μ₀ = 1.10
Bounds: [0.85, 1.50]

--- Optimization Result ---
Optimal Service Rate (μ): [value] customers/minute
Server Utilization (ρ): [value] ([percentage]%)
Average Waiting Time: [value] minutes
Average Queue Length: [value] customers

--- Convergence ---
Function Evaluations: [count] (vs 21 in grid search)
Iterations: [count]
Success: [True/False]
Message: [optimization message]

--- Comparison to 1.702 Grid Search ---
Grid Search Optimal μ: 1.10
scipy.optimize Optimal μ: [value]
Difference: [percentage]%
Efficiency: [X]% fewer simulations
```

### 6. Validation

**Correctness Checks**:
- Optimal μ is within bounds [0.85, 1.50]
- Optimal ρ is within target [0.70, 0.85]
- Fewer function evaluations than grid search (efficiency test)
- Result similar to 1.702 grid search (validation test)
- Reproducibility: Same seed, same initial guess → same result

**Theoretical Validation**:
- Optimal ρ = λ/μ should match theoretical formula
- Waiting time should be close to theoretical Wq = ρ / (μ - λ)

### 7. Visualization (Optional but Recommended)

If implemented, include:
- Convergence plot: Objective value vs iteration
- Search path: μ values tested by optimizer
- Comparison to grid search: Mark grid points vs optimization path

## Technical Constraints

### Required Libraries

- **salabim**: Discrete event simulation (from 1.700)
- **scipy**: Scientific optimization (scipy.optimize.minimize)
- **pandas** (optional): Results formatting
- **numpy**: Numerical operations
- **matplotlib** (optional): Visualization

### Programming Language

- **Python 3.8+**

### Code Organization

**Recommended Structure**:
```
mm1_scipy_optimize.py
├── MM1Simulation class (from 1.700 or reimplemented)
├── objective_function(mu, lambda_rate, duration, seed)
│   ├── Run simulation with given μ
│   ├── Check feasibility (ρ constraint)
│   └── Return cost or penalty
├── optimize_service_rate()
│   ├── Setup scipy.optimize.minimize
│   ├── Run optimization
│   └── Extract results
└── main()
    ├── Execute optimization
    ├── Display results
    └── (Optional) Plot convergence
```

## Success Criteria

1. **Functional**: Optimization completes successfully
2. **Correct**: Optimal μ within bounds and ρ within target
3. **Efficient**: Fewer simulations than grid search (< 21)
4. **Accurate**: Result similar to 1.702 grid search optimal (μ ≈ 1.10)
5. **Clear Output**: Results presented with convergence info
6. **Reproducible**: Fixed seed + initial guess ensures identical results

## Expected Scope

- **Estimated LOC**: 180-280 lines total
  - M/M/1 simulation: 80-120 lines (reuse from 1.700 or simplify)
  - Objective function: 20-40 lines
  - Optimization setup: 30-50 lines
  - Results formatting: 30-50 lines
  - (Optional) Visualization: +40-80 lines
- **Core Components**: Simulation wrapper, objective function, scipy.optimize interface, results summary
- **External Dependencies**: salabim, scipy, (optional) pandas, numpy, matplotlib

## Example Output

```
=== scipy.optimize Optimization Results ===
Algorithm: Nelder-Mead (derivative-free)
Fixed Parameters: λ=0.8, Duration=480 min, Seed=42
Initial Guess: μ₀ = 1.10
Bounds: [0.85, 1.50]
Target Utilization: 0.70 ≤ ρ ≤ 0.85

--- Optimization Convergence ---
Iteration  μ        Waiting Time  Feasible?
    0     1.100         1.552        Yes
    1     1.150         2.249        No  (ρ=0.696, too low)
    2     1.050         2.387        Yes
    3     1.100         1.552        Yes
    ...

--- Final Result ---
Optimal Service Rate (μ): 1.10 customers/minute
Server Utilization (ρ): 0.727 (72.7%)
Average Waiting Time: 1.55 minutes
Average Queue Length: 1.17 customers

--- Convergence Statistics ---
Function Evaluations: 12 (vs 21 in grid search)
Iterations: 8
Success: True
Message: Optimization terminated successfully
Efficiency Gain: 43% fewer simulations

--- Validation vs 1.702 Grid Search ---
Grid Search Optimal μ: 1.10
scipy.optimize Optimal μ: 1.10
Match: ✅ Exact match
```

## Explicit Exclusions

**Do NOT implement**:
- Gradient-based optimization (BFGS, L-BFGS-B) → simulation has no gradient
- Multi-objective optimization (waiting time + utilization)
- Global optimization (basin-hopping, differential evolution)
- Constraint satisfaction via Lagrange multipliers (use penalty method)
- Multiple servers (M/M/c)
- Real-time optimization
- GUI interface
- Database storage

**Focus**: Simple Nelder-Mead optimization of simulation objective.

## Research Questions

This experiment answers:
1. Does scipy.optimize integration favor Method 4 (library integration pattern)?
2. Or does simulation pattern still dominate (Method 3 wins)?
3. Is optimization library complexity sufficient to shift from M3 to M4?
4. How do methodologies handle stochastic objective functions (simulation noise)?
5. Will this reach ROBUST confidence (N=4) for Simulation & Optimization?

## Success Pattern Prediction

Based on 1.700-1.702 (Method 3 won all 3):
- **Expected Winner**: Method 3 (Pure TDD)
- **Method 3 Advantage**: Optimization is still algorithmic (deterministic search)
- **Method 4 Chance**: scipy.optimize is complex scientific library (may favor adaptive approach)
- **Method 2 Risk**: May over-engineer for Nelder-Mead (simple algorithm)
- **Method 1 Risk**: May not validate convergence or constraint handling

**Key Question**: Will scipy.optimize complexity tip balance toward Method 4?

## Comparison to 1.702 Grid Search

| Aspect | 1.702 Grid Search | 1.703 scipy.optimize |
|--------|-------------------|----------------------|
| **Algorithm** | Exhaustive search | Nelder-Mead |
| **Simulations** | 21 (all grid points) | ~10-15 (adaptive) |
| **Deterministic** | Yes (same grid each time) | Yes (same seed + initial guess) |
| **Complexity** | Simple loop | Scientific library integration |
| **Optimal μ** | 1.10 | Should be ~1.10 |
| **Libraries** | salabim + pandas | salabim + scipy + pandas |

**Hypothesis**: Similar results, but scipy.optimize tests library integration pattern.

## Acceptance Test

**Minimum Viable Implementation**:
```python
# Run optimization
result = optimize_service_rate(
    lambda_rate=0.8,
    initial_mu=1.10,
    bounds=(0.85, 1.50),
    duration=480,
    seed=42
)

# Verify
assert result['success'] == True
assert 0.85 <= result['optimal_mu'] <= 1.50
assert 0.70 <= result['rho'] <= 0.85
assert result['num_evaluations'] < 21  # More efficient than grid search
assert abs(result['optimal_mu'] - 1.10) < 0.10  # Similar to grid search
```
