# Experiment 1.702: Grid Search + Simulation Integration

## Experiment Overview

**Experiment Number**: 1.702
**Domain**: 1.7XX - Simulation & Optimization
**Libraries**: salabim (DES) + pandas (data analysis) + itertools/numpy (grid search)
**Builds On**: 1.700 (Basic M/M/1 Queue)
**Applications**: Parameter tuning for any simulation model, optimal resource allocation, capacity planning

## Task Description

Build a grid search optimizer that finds optimal parameters for an M/M/1 queue simulation to minimize average customer waiting time while maintaining target server utilization.

**Problem**: Given budget constraints, find the optimal service rate (μ) that minimizes customer wait time while keeping server utilization between 70-85%.

## Core Requirements

### 1. Simulation Component (from 1.700)

Reuse or reimplement basic M/M/1 queue with:
- Configurable arrival rate (λ) and service rate (μ)
- Statistics collection (waiting time, utilization, queue length)
- Random seed for reproducibility

### 2. Grid Search Parameters

**Fixed**:
- Arrival rate: λ = 0.8 customers/minute (business demand, can't change)
- Simulation duration: 480 minutes (8 hours)
- Random seed: 42 (for reproducibility)

**Search Space** (service rate μ):
- Range: 0.85 to 1.50 customers/minute (21 points)
- Step: 0.05 customers/minute
- Grid: [0.85, 0.90, 0.95, 1.00, 1.05, ..., 1.45, 1.50]

### 3. Objective Function

**Primary Goal**: Minimize average waiting time (Wq)

**Constraint**: Server utilization (ρ = λ/μ) must be between 0.70 and 0.85
- Below 0.70: Server idle too much (wasted capacity)
- Above 0.85: Queue becomes too unstable (poor service)

### 4. Grid Search Algorithm

For each service rate μ in search space:
1. Run M/M/1 simulation with (λ, μ, duration, seed)
2. Collect statistics (Wq, ρ, Lq, etc.)
3. Check if ρ is within target range [0.70, 0.85]
4. Store results in structured format

### 5. Results Analysis

**Output DataFrame** (pandas recommended):

| Service Rate (μ) | Utilization (ρ) | Avg Wait Time (Wq) | Avg Queue Length (Lq) | Feasible? |
|------------------|-----------------|--------------------|-----------------------|-----------|
| 0.85             | 0.941           | 12.34              | 9.87                  | No        |
| 0.90             | 0.889           | 7.11               | 6.40                  | No        |
| 0.95             | 0.842           | 4.48               | 3.78                  | **Yes**   |
| ...              | ...             | ...                | ...                   | ...       |

**Summary Report**:
```
=== Grid Search Optimization Results ===
Search Space: μ ∈ [0.85, 1.50], step=0.05 (21 points)
Fixed Parameters: λ=0.8, Duration=480 min, Seed=42
Target Utilization: 0.70 ≤ ρ ≤ 0.85

--- Optimal Solution ---
Best Service Rate (μ): [value] customers/minute
Server Utilization (ρ): [value] ([percentage]%)
Average Waiting Time: [value] minutes
Average Queue Length: [value] customers

--- Comparison ---
All Tested Configurations: [count]
Feasible Configurations: [count] (within target utilization)
Best vs Worst (feasible): [reduction]% wait time improvement
```

### 6. Visualization (Optional but Recommended)

If implemented, include plots:
- Waiting time vs service rate (with feasible region highlighted)
- Utilization vs service rate (with target band marked)
- Trade-off curve: Utilization vs waiting time

### 7. Validation

**Correctness Checks**:
- All 21 grid points executed
- Results match theoretical M/M/1 formulas (within statistical variation)
- Optimal μ is within feasible region (0.70 ≤ ρ ≤ 0.85)
- Reproducibility: Same seed → same results

**Theoretical Validation**:
- For each μ, theoretical ρ = λ/μ
- Theoretical Wq = ρ / (μ - λ)
- Simulation results should be within ~10% of theoretical values

## Technical Constraints

### Required Libraries

- **salabim**: Discrete event simulation (from 1.700)
- **pandas**: Data analysis and results table
- **numpy** (optional): Grid generation, numerical operations
- **matplotlib** (optional): Visualization

### Programming Language

- **Python 3.8+**

### Code Organization

**Recommended Structure**:
```
mm1_grid_search.py
├── MM1Simulation class (from 1.700 or reimplemented)
├── grid_search() function
│   ├── Define search space
│   ├── Run simulations loop
│   ├── Collect results
│   └── Build DataFrame
├── find_optimal() function
│   ├── Filter feasible solutions
│   └── Select minimum wait time
└── main()
    ├── Execute grid search
    ├── Display results
    └── (Optional) Plot visualization
```

## Success Criteria

1. **Functional**: All 21 grid points execute successfully
2. **Correct**: Simulation results match theoretical M/M/1 expectations
3. **Optimal**: Correctly identifies best service rate within constraints
4. **Clear Output**: Results presented in structured table + summary
5. **Reproducible**: Fixed seed ensures identical results
6. **Efficient**: Completes in reasonable time (<60 seconds for all 21 runs)

## Expected Scope

- **Estimated LOC**: 150-250 lines total
  - M/M/1 simulation: 80-120 lines (reuse from 1.700 or simplify)
  - Grid search logic: 40-80 lines
  - Results formatting: 30-50 lines
- **Core Components**: Simulation wrapper, grid search loop, pandas DataFrame, results summary
- **External Dependencies**: salabim, pandas, (optional) numpy, matplotlib

## Example Output

```
=== Grid Search Optimization Results ===
Search Space: μ ∈ [0.85, 1.50], step=0.05 (21 points)
Fixed Parameters: λ=0.8, Duration=480 min, Seed=42
Target Utilization: 0.70 ≤ ρ ≤ 0.85

--- Results Table ---
   μ      ρ     Wq (min)   Lq     Feasible
0  0.85  0.941    12.34   9.87      No
1  0.90  0.889     7.11   6.40      No
2  0.95  0.842     4.48   3.78     Yes
3  1.00  0.800     3.98   3.18     Yes
4  1.05  0.762     3.12   2.50     Yes
...
20 1.50  0.533     0.85   0.68     No

--- Optimal Solution ---
Best Service Rate (μ): 1.10 customers/minute
Server Utilization (ρ): 0.727 (72.7%)
Average Waiting Time: 2.76 minutes
Average Queue Length: 2.21 customers
Total Configurations Tested: 21
Feasible Configurations: 7
Improvement: 38% faster than worst feasible option
```

## Explicit Exclusions

**Do NOT implement**:
- Advanced optimization (gradient descent, genetic algorithms) → See 1.703
- Multi-objective optimization (Pareto frontier)
- Dynamic arrival rates
- Multiple servers (M/M/c)
- Real-time optimization
- Machine learning-based optimization
- GUI interface
- Database storage

**Focus**: Simple exhaustive grid search over discrete parameter space.

## Research Questions

This experiment answers:
1. Which methodology handles multi-library integration (salabim + pandas)?
2. Do TDD approaches struggle with optimization loops?
3. Does Method 2 over-engineer for simple grid search?
4. Can Method 4 strategically test optimization correctness without testing every grid point?
5. How do methodologies balance simulation code vs optimization code organization?

## Success Pattern Prediction

Based on 1.700 (Method 3 won) and library wrapper patterns (Method 4 wins):
- **Expected Winner**: Method 3 or Method 4
- **Method 3 Advantage**: Deterministic grid search favors TDD
- **Method 4 Advantage**: Multi-library integration may benefit from adaptive approach
- **Method 2 Risk**: May over-engineer for simple exhaustive search
- **Method 1 Risk**: May lack proper validation of optimization correctness

## Acceptance Test

**Minimum Viable Implementation**:
```python
# Run grid search
results = grid_search(
    lambda_rate=0.8,
    mu_range=np.arange(0.85, 1.51, 0.05),
    duration=480,
    seed=42
)

# Find optimal
optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

# Verify
assert len(results) == 21
assert optimal['mu'] >= 0.85 and optimal['mu'] <= 1.50
assert optimal['rho'] >= 0.70 and optimal['rho'] <= 0.85
assert optimal == min(feasible results by Wq)
```
