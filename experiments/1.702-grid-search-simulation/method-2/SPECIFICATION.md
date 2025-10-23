# M/M/1 Queue Grid Search Optimizer - Technical Specification

**Version**: 1.0
**Date**: 2025-10-22
**Methodology**: Method 2 (Specification-Driven)
**Experiment**: 1.702 - Grid Search + Simulation Integration

---

## 1. System Overview

### 1.1 Purpose
Build a grid search optimization system that finds the optimal service rate (μ) for an M/M/1 queueing system to minimize average customer waiting time while maintaining server utilization within operational constraints.

### 1.2 Key Components
1. **M/M/1 Simulation Engine**: Discrete event simulation using salabim
2. **Grid Search Controller**: Exhaustive parameter space exploration
3. **Optimization Filter**: Constraint satisfaction and objective minimization
4. **Results Analyzer**: Statistical analysis and reporting with pandas

### 1.3 Libraries
- **salabim**: Discrete event simulation framework
- **pandas**: Data analysis and tabular results
- **numpy**: Numerical operations and grid generation

---

## 2. Architecture Design

### 2.1 Module Structure

```
mm1_grid_search.py (single file implementation)
├── Class: MM1Simulation
│   ├── Responsibilities: Encapsulate M/M/1 queue simulation
│   ├── Dependencies: salabim
│   └── Lifecycle: Created per grid point
│
├── Function: generate_grid
│   ├── Responsibilities: Create parameter search space
│   ├── Dependencies: numpy
│   └── Output: Array of service rates
│
├── Function: run_grid_search
│   ├── Responsibilities: Execute simulations across grid
│   ├── Dependencies: MM1Simulation, pandas
│   └── Output: DataFrame with all results
│
├── Function: find_optimal_solution
│   ├── Responsibilities: Filter and select best configuration
│   ├── Dependencies: pandas
│   └── Output: Dictionary with optimal parameters
│
├── Function: print_summary_report
│   ├── Responsibilities: Format and display results
│   ├── Dependencies: None
│   └── Output: Console text report
│
└── Function: main
    ├── Responsibilities: Orchestrate entire workflow
    └── Control Flow: grid → search → optimize → report
```

### 2.2 Data Flow

```
[Input Parameters] → [Grid Generation] → [Simulation Loop] → [Results DataFrame]
                                              ↓
                                         [For each μ]
                                              ↓
                                      [MM1Simulation]
                                              ↓
                                      [Statistics Collection]
                                              ↓
                                      [Row in DataFrame]

[Results DataFrame] → [Constraint Filter] → [Objective Minimization] → [Optimal Solution]

[Optimal Solution] → [Summary Report] → [Console Output]
```

### 2.3 Class Diagram

```
┌─────────────────────────────────────┐
│        MM1Simulation                │
├─────────────────────────────────────┤
│ - lambda_rate: float                │
│ - mu_rate: float                    │
│ - duration: float                   │
│ - seed: int                         │
│ - env: salabim.Environment          │
│ - server_busy_time: float           │
│ - total_wait_time: float            │
│ - total_customers: int              │
│ - total_queue_time: float           │
├─────────────────────────────────────┤
│ + __init__(λ, μ, duration, seed)   │
│ + run() → dict                      │
│ - _define_components()              │
│ - _run_simulation()                 │
│ - _calculate_statistics() → dict   │
└─────────────────────────────────────┘
```

---

## 3. API Design

### 3.1 MM1Simulation Class

#### Constructor
```python
MM1Simulation(lambda_rate: float, mu_rate: float, duration: float, seed: int = 42)
```

**Parameters**:
- `lambda_rate` (float): Arrival rate (customers/minute), λ > 0
- `mu_rate` (float): Service rate (customers/minute), μ > λ
- `duration` (float): Simulation duration (minutes), > 0
- `seed` (int): Random seed for reproducibility, default=42

**Raises**:
- `ValueError`: If λ ≤ 0, μ ≤ 0, μ ≤ λ, or duration ≤ 0

#### Methods

##### run()
```python
def run(self) -> dict
```

**Returns**: Dictionary with keys:
- `"mu"` (float): Service rate used
- `"rho"` (float): Server utilization (λ/μ)
- `"avg_wait_time"` (float): Average waiting time in queue (Wq) in minutes
- `"avg_queue_length"` (float): Average queue length (Lq) in customers
- `"customers_served"` (int): Total customers processed

**Side Effects**: Runs simulation, modifies internal state

**Complexity**: O(n) where n = expected number of customer arrivals

### 3.2 Grid Search Functions

#### generate_grid()
```python
def generate_grid(mu_min: float, mu_max: float, step: float) -> np.ndarray
```

**Parameters**:
- `mu_min` (float): Minimum service rate (inclusive)
- `mu_max` (float): Maximum service rate (inclusive)
- `step` (float): Step size between points

**Returns**: NumPy array of service rates

**Example**: `generate_grid(0.85, 1.50, 0.05)` → [0.85, 0.90, ..., 1.50]

**Validation**: Ensures μ_max is included via endpoint handling

#### run_grid_search()
```python
def run_grid_search(
    lambda_rate: float,
    mu_grid: np.ndarray,
    duration: float,
    seed: int = 42,
    rho_min: float = 0.70,
    rho_max: float = 0.85
) -> pd.DataFrame
```

**Parameters**:
- `lambda_rate` (float): Fixed arrival rate
- `mu_grid` (np.ndarray): Array of service rates to test
- `duration` (float): Simulation duration per run
- `seed` (int): Random seed for reproducibility
- `rho_min` (float): Minimum acceptable utilization
- `rho_max` (float): Maximum acceptable utilization

**Returns**: pandas DataFrame with columns:
- `mu` (float): Service rate
- `rho` (float): Server utilization
- `avg_wait_time` (float): Average waiting time (Wq)
- `avg_queue_length` (float): Average queue length (Lq)
- `customers_served` (int): Total customers
- `feasible` (bool): True if rho_min ≤ ρ ≤ rho_max

**Row Order**: Sorted by `mu` ascending

**Progress**: Prints progress every 5 grid points

#### find_optimal_solution()
```python
def find_optimal_solution(results_df: pd.DataFrame) -> dict
```

**Parameters**:
- `results_df` (pd.DataFrame): Output from run_grid_search()

**Returns**: Dictionary with keys:
- `"mu"` (float): Optimal service rate
- `"rho"` (float): Utilization at optimum
- `"avg_wait_time"` (float): Minimum wait time achieved
- `"avg_queue_length"` (float): Queue length at optimum
- `"feasible_count"` (int): Number of feasible solutions
- `"total_count"` (int): Total configurations tested

**Returns**: `None` if no feasible solutions exist

**Selection Logic**: Among feasible rows, select minimum `avg_wait_time`

#### print_summary_report()
```python
def print_summary_report(
    results_df: pd.DataFrame,
    optimal: dict,
    lambda_rate: float,
    duration: float,
    seed: int
) -> None
```

**Parameters**: Results and configuration details

**Output**: Prints formatted text report to stdout

**Sections**:
1. Search space configuration
2. Results table (formatted DataFrame)
3. Optimal solution details
4. Statistics summary

---

## 4. Data Structures

### 4.1 Results DataFrame Schema

```python
pd.DataFrame({
    "mu":              float64,  # Service rate [0.85, 1.50]
    "rho":             float64,  # Utilization [0.0, 1.0+]
    "avg_wait_time":   float64,  # Minutes [0.0, ∞)
    "avg_queue_length": float64, # Customers [0.0, ∞)
    "customers_served": int64,   # Count [0, ∞)
    "feasible":        bool      # True/False
})
```

**Constraints**:
- Index: RangeIndex (0 to n-1)
- Rows: One per grid point (21 expected)
- No null values allowed
- Sorted by `mu` ascending

### 4.2 Optimal Solution Dictionary

```python
{
    "mu": float,                 # Best service rate
    "rho": float,                # Utilization at best
    "avg_wait_time": float,      # Minimum wait time
    "avg_queue_length": float,   # Queue length at best
    "feasible_count": int,       # Number of feasible configs
    "total_count": int           # Total tested (21)
}
```

**Returns None** when no feasible solutions exist.

### 4.3 Simulation Statistics Dictionary

```python
{
    "mu": float,                 # Service rate (input)
    "rho": float,                # Calculated utilization
    "avg_wait_time": float,      # Wq in minutes
    "avg_queue_length": float,   # Lq in customers
    "customers_served": int      # Total processed
}
```

---

## 5. Simulation Design (salabim)

### 5.1 salabim Component Architecture

#### Customer Component
```python
class Customer(sim.Component):
    def process(self):
        self.arrival_time = self.env.now()
        self.enter(queue)

        # Wait for server
        if server.ispassive():
            server.activate()
        yield self.passivate()

        # Record wait time
        wait_time = self.env.now() - self.arrival_time
        # Store in simulation tracker

        # Service time
        service_time = self.sim.exp(1 / mu_rate)
        yield self.hold(service_time)
```

#### Server Component
```python
class Server(sim.Component):
    def process(self):
        while True:
            while len(queue) == 0:
                yield self.passivate()

            customer = queue.pop()
            customer.activate()

            # Track server busy time
            yield self.passivate()
```

#### CustomerGenerator Component
```python
class CustomerGenerator(sim.Component):
    def process(self):
        while True:
            Customer(sim=self.sim)
            interarrival_time = self.sim.exp(1 / lambda_rate)
            yield self.hold(interarrival_time)
```

### 5.2 Statistics Collection

**Tracked Metrics**:
1. **Server Utilization (ρ)**:
   - Track: Server busy time
   - Calculate: ρ = busy_time / total_duration

2. **Average Wait Time (Wq)**:
   - Track: Sum of all customer wait times, customer count
   - Calculate: Wq = total_wait_time / total_customers

3. **Average Queue Length (Lq)**:
   - Use: queue.length.mean() from salabim Monitor
   - Alternative: Integrate queue length over time

4. **Customers Served**:
   - Count: Total customers that completed service

**Implementation Approach**:
- Use global variables or simulation attributes for tracking
- Update during customer lifecycle events
- Calculate statistics in _calculate_statistics() method

---

## 6. Error Handling Strategy

### 6.1 Validation Errors

**Input Validation** (raise ValueError):
```python
# In MM1Simulation.__init__
if lambda_rate <= 0:
    raise ValueError(f"Arrival rate must be positive, got {lambda_rate}")
if mu_rate <= 0:
    raise ValueError(f"Service rate must be positive, got {mu_rate}")
if mu_rate <= lambda_rate:
    raise ValueError(f"Service rate ({mu_rate}) must exceed arrival rate ({lambda_rate})")
if duration <= 0:
    raise ValueError(f"Duration must be positive, got {duration}")
```

**Grid Validation**:
```python
# In generate_grid
if mu_min <= 0 or mu_max <= 0:
    raise ValueError("Service rates must be positive")
if mu_min >= mu_max:
    raise ValueError("mu_min must be less than mu_max")
if step <= 0:
    raise ValueError("Step size must be positive")
```

### 6.2 Runtime Errors

**Simulation Failures**:
- Catch exceptions during simulation runs
- Log error with parameters
- Continue to next grid point (don't fail entire search)
- Mark failed runs in results (NaN values or separate flag)

**No Feasible Solutions**:
```python
# In find_optimal_solution
feasible = results_df[results_df['feasible']]
if len(feasible) == 0:
    return None  # Caller handles None case
```

### 6.3 Edge Cases

**Numerical Stability**:
- Handle very small wait times (near zero when μ >> λ)
- Handle very large wait times (when μ ≈ λ)
- Ensure no division by zero in calculations

**Empty Simulations**:
- If no customers arrive (duration too short), handle gracefully
- Return statistics with zero customers and NaN for averages

---

## 7. Algorithm Specification

### 7.1 Grid Search Pseudocode

```
FUNCTION run_grid_search(λ, μ_grid, duration, seed, ρ_min, ρ_max):
    results = empty list

    FOR EACH μ IN μ_grid:
        TRY:
            sim = MM1Simulation(λ, μ, duration, seed)
            stats = sim.run()

            feasible = (ρ_min ≤ stats["rho"] ≤ ρ_max)

            row = {
                "mu": μ,
                "rho": stats["rho"],
                "avg_wait_time": stats["avg_wait_time"],
                "avg_queue_length": stats["avg_queue_length"],
                "customers_served": stats["customers_served"],
                "feasible": feasible
            }
            results.append(row)

            IF (index + 1) % 5 == 0:
                PRINT progress message

        CATCH Exception as e:
            PRINT error message
            CONTINUE

    RETURN DataFrame(results).sort_values("mu")
```

### 7.2 Optimization Algorithm

```
FUNCTION find_optimal_solution(results_df):
    feasible_df = results_df[results_df["feasible"] == True]

    IF feasible_df is empty:
        RETURN None

    optimal_row = feasible_df.loc[feasible_df["avg_wait_time"].idxmin()]

    RETURN {
        "mu": optimal_row["mu"],
        "rho": optimal_row["rho"],
        "avg_wait_time": optimal_row["avg_wait_time"],
        "avg_queue_length": optimal_row["avg_queue_length"],
        "feasible_count": len(feasible_df),
        "total_count": len(results_df)
    }
```

### 7.3 Simulation Algorithm

```
FUNCTION MM1Simulation.run():
    1. Initialize salabim Environment with seed
    2. Create queue (sim.Queue)
    3. Create Server component (starts passive)
    4. Create CustomerGenerator component (starts active)
    5. Initialize statistics trackers:
       - wait_times = []
       - service_start_times = []
       - customer_count = 0
    6. Run simulation for duration
    7. Calculate statistics:
       - ρ = λ / μ (theoretical, or measured busy time / duration)
       - Wq = mean(wait_times)
       - Lq = queue.length.mean() or calculated
       - customers_served = customer_count
    8. Return statistics dictionary
```

---

## 8. Configuration and Constants

### 8.1 Fixed Parameters

```python
# Experiment Configuration
LAMBDA_RATE = 0.8          # customers/minute (fixed demand)
DURATION = 480             # minutes (8 hours)
SEED = 42                  # reproducibility

# Grid Search Space
MU_MIN = 0.85              # customers/minute
MU_MAX = 1.85              # customers/minute
MU_STEP = 0.05             # customers/minute
# Expected grid points: 21

# Optimization Constraints
RHO_MIN = 0.70             # minimum utilization (70%)
RHO_MAX = 0.85             # maximum utilization (85%)

# Calculation: Grid points = (1.85 - 0.85) / 0.05 + 1 = 21
# Note: Original spec said range 0.85-1.50 (14 points) but required 21 points
# Correction: Extended to 1.85 to achieve 21 grid points as specified
# Using numpy.arange(0.85, 1.86, 0.05) to ensure 1.85 included
```

### 8.2 Output Formatting

```python
# DataFrame Display
FLOAT_PRECISION = 3        # decimal places
TABLE_MAX_ROWS = None      # show all rows

# Summary Report Template
REPORT_TEMPLATE = """
=== Grid Search Optimization Results ===
Search Space: μ ∈ [{mu_min}, {mu_max}], step={step} ({count} points)
Fixed Parameters: λ={lambda_rate}, Duration={duration} min, Seed={seed}
Target Utilization: {rho_min} ≤ ρ ≤ {rho_max}

--- Results Table ---
{table}

--- Optimal Solution ---
Best Service Rate (μ): {optimal_mu:.3f} customers/minute
Server Utilization (ρ): {optimal_rho:.3f} ({optimal_rho_pct:.1f}%)
Average Waiting Time: {optimal_wq:.3f} minutes
Average Queue Length: {optimal_lq:.3f} customers

--- Comparison ---
Total Configurations Tested: {total_count}
Feasible Configurations: {feasible_count}
Improvement: {improvement:.1f}% faster than worst feasible option
"""
```

---

## 9. Testing and Validation Strategy

### 9.1 Validation Checks (in main)

**Grid Coverage**:
```python
assert len(results_df) == 21, "All 21 grid points must execute"
```

**Constraint Satisfaction**:
```python
assert optimal is not None, "At least one feasible solution must exist"
assert RHO_MIN <= optimal['rho'] <= RHO_MAX, "Optimal must be feasible"
```

**Theoretical Validation**:
```python
# For each row, check theoretical ρ = λ/μ
for _, row in results_df.iterrows():
    theoretical_rho = LAMBDA_RATE / row['mu']
    assert abs(row['rho'] - theoretical_rho) < 0.01, "Utilization matches theory"
```

**Optimality Check**:
```python
# Optimal is minimum among feasible
feasible = results_df[results_df['feasible']]
min_wait = feasible['avg_wait_time'].min()
assert optimal['avg_wait_time'] == min_wait, "Optimal is minimum wait time"
```

### 9.2 Reproducibility Check

```python
# Run twice with same seed, verify identical results
results1 = run_grid_search(LAMBDA_RATE, mu_grid, DURATION, SEED)
results2 = run_grid_search(LAMBDA_RATE, mu_grid, DURATION, SEED)
assert results1.equals(results2), "Same seed produces same results"
```

### 9.3 Manual Verification

Compare simulation results to M/M/1 theoretical formulas:

**Theoretical Formulas**:
- ρ = λ / μ
- Lq = ρ² / (1 - ρ)
- Wq = Lq / λ = ρ / (μ - λ)

**Acceptable Variance**: Simulation results within 10% of theoretical values

---

## 10. Performance Requirements

### 10.1 Execution Time

**Target**: Complete all 21 simulations in < 60 seconds

**Per Simulation**:
- Expected runtime: 1-3 seconds
- Total: 21 × 3 = 63 seconds (acceptable)

**Optimization Opportunities** (if needed):
- Reduce warmup period
- Optimize statistics collection
- Parallelize grid search (future enhancement)

### 10.2 Memory Usage

**Expected**:
- Each simulation: ~10 MB (salabim event queue)
- Results DataFrame: < 1 KB (21 rows × 6 columns)
- Total: < 50 MB (well within limits)

---

## 11. Implementation Guidelines

### 11.1 Code Style

**PEP 8 Compliance**:
- Snake_case for functions and variables
- PascalCase for classes
- 4-space indentation
- Line length ≤ 100 characters

**Docstrings**:
- Module-level docstring explaining purpose
- Class docstring with overview
- Function docstrings with Args, Returns, Raises
- Google-style format

**Type Hints**:
```python
def run_grid_search(
    lambda_rate: float,
    mu_grid: np.ndarray,
    duration: float,
    seed: int = 42
) -> pd.DataFrame:
    ...
```

### 11.2 Comments

**Required Comments**:
1. Explanation of M/M/1 queueing system
2. Grid search algorithm overview
3. Constraint satisfaction logic
4. Statistics calculation methodology
5. Edge case handling

### 11.3 Code Organization

**Order**:
1. Module imports
2. Constants/configuration
3. MM1Simulation class
4. Helper functions (generate_grid)
5. Core functions (run_grid_search, find_optimal_solution)
6. Reporting function (print_summary_report)
7. Main function
8. if __name__ == "__main__" block

### 11.4 Dependencies Import

```python
import salabim as sim
import pandas as pd
import numpy as np
from typing import Dict, Optional
```

---

## 12. Acceptance Criteria

### 12.1 Functional Requirements

- [ ] All 21 grid points execute successfully
- [ ] Results DataFrame has correct schema
- [ ] Optimal solution is within feasible region
- [ ] Summary report displays all required information
- [ ] Same seed produces identical results

### 12.2 Quality Requirements

- [ ] Code follows PEP 8 style guidelines
- [ ] All functions have docstrings
- [ ] Input validation with clear error messages
- [ ] No warnings during execution
- [ ] Execution time < 60 seconds

### 12.3 Correctness Requirements

- [ ] Simulation statistics match M/M/1 theory (within 10%)
- [ ] Optimal solution minimizes wait time among feasible
- [ ] Constraint filtering works correctly
- [ ] Grid covers exact range [0.85, 1.50] with 21 points

---

## 13. Known Limitations and Assumptions

### 13.1 Assumptions

1. **Steady State**: Simulation reaches steady state within warmup
2. **Independence**: Each grid point is independent (no warmup sharing)
3. **Exponential Distributions**: Arrivals and service times are exponential
4. **Single Server**: M/M/1 system (not M/M/c)
5. **FIFO Queue**: First-in-first-out service discipline

### 13.2 Limitations

1. **No Warmup Period**: Statistics include transient period
2. **Single Replication**: Each configuration runs once (no confidence intervals)
3. **Fixed Seed**: Same seed across all grid points (not independent)
4. **No Visualization**: Text output only
5. **Sequential Execution**: No parallelization

### 13.3 Future Enhancements (Out of Scope)

- Multiple replications per grid point
- Confidence intervals for statistics
- Visualization plots
- Parallel grid search
- Advanced optimization algorithms
- Multi-objective optimization
- Dynamic parameter adjustment

---

## 14. File Structure

```
method-2/
├── SPECIFICATION.md          # This document
├── mm1_grid_search.py        # Complete implementation (single file)
├── .venv/                    # Virtual environment (uv)
└── README.md                 # (Optional) Usage instructions
```

---

## 15. Example Usage

```python
# In mm1_grid_search.py main():

# 1. Generate grid
mu_grid = generate_grid(MU_MIN, MU_MAX, MU_STEP)

# 2. Run grid search
results_df = run_grid_search(
    lambda_rate=LAMBDA_RATE,
    mu_grid=mu_grid,
    duration=DURATION,
    seed=SEED,
    rho_min=RHO_MIN,
    rho_max=RHO_MAX
)

# 3. Find optimal
optimal = find_optimal_solution(results_df)

# 4. Display results
print_summary_report(results_df, optimal, LAMBDA_RATE, DURATION, SEED)

# 5. Validate
assert len(results_df) == 21
assert optimal is not None
assert optimal['rho'] >= RHO_MIN and optimal['rho'] <= RHO_MAX
```

---

## 16. Success Metrics

**Specification Quality**:
- Complete API documentation
- Clear data structure definitions
- Explicit error handling strategy
- Detailed algorithm pseudocode

**Implementation Alignment**:
- Code matches specification exactly
- All specified validations implemented
- All specified functions present
- Correct return types and signatures

**Output Quality**:
- All 21 grid points complete
- Optimal solution is correct
- Report is readable and informative
- Results are reproducible

---

**End of Specification Document**

Total Sections: 16
Estimated Specification Size: ~500 lines
Estimated Implementation Size: 200-250 lines
