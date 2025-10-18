# Side-by-Side Comparison Script

This script runs all 4 M/M/1 queue implementations and shows their outputs side-by-side for easy comparison.

## Prerequisites

Install `uv` (fast Python package manager):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or if you already have it:
```bash
uv --version
```

## Quick Start

### Run comparison with default parameters:
```bash
python compare_all_methods.py
```

### Run with custom parameters:
```bash
python compare_all_methods.py --lambda-rate 0.9 --duration 240
```

### Skip environment setup (if already set up):
```bash
python compare_all_methods.py --skip-setup
```

## What It Does

### Phase 1: Environment Setup
- Creates virtual environments for each method using `uv venv`
- Installs dependencies (salabim, greenlet) using `uv pip`
- Fast parallel installation

### Phase 2: Running Simulations
- Executes each of the 4 implementations
- Shows full output from each method
- Measures execution time

### Phase 3: Side-by-Side Comparison
Shows comparison table with:
- Development time
- Lines of code
- Execution time
- Simulation results (arrivals, wait time, queue length, utilization)

## Example Output

```
================================================================================
                M/M/1 QUEUE SIMULATION - ALL METHODS COMPARISON
================================================================================

Simulation Parameters:
  λ (arrival rate): 0.8 customers/min
  μ (service rate): 1.0 customers/min
  Duration: 480 minutes
  Random seed: 42
  ρ (utilization): 0.80

────────────────────────────────────────────────────────────────────────────────
METHOD 1: Immediate Implementation
────────────────────────────────────────────────────────────────────────────────
Development: 20 min, 109 LOC
Running simulation...

[... output ...]

────────────────────────────────────────────────────────────────────────────────
                        SIDE-BY-SIDE COMPARISON
────────────────────────────────────────────────────────────────────────────────

Metric                    M1              M2              M3              M4
─────────────────────────────────────────────────────────────────────────────────────────
Development Time          20 min          95 min          9 min ⚡        35 min
Total Code                109 LOC         1,583 LOC       647 LOC         673 LOC
Execution Time            0.234s          0.245s          0.231s          0.238s
─────────────────────────────────────────────────────────────────────────────────────────
Total Arrivals            353             376             353             353
Total Served              348             376             348             348
Avg Wait Time (min)       2.22            3.73            2.19            2.22
Avg Queue Length          1.63            2.92            1.63            1.63
Server Utilization        68.4%           80.3%           68.4%           68.4%
```

## Command-Line Options

```
usage: compare_all_methods.py [-h] [--lambda-rate LAMBDA_RATE]
                              [--service-rate SERVICE_RATE]
                              [--duration DURATION] [--seed SEED]
                              [--skip-setup]

optional arguments:
  -h, --help            show this help message and exit
  --lambda-rate LAMBDA_RATE
                        Arrival rate (default: 0.8)
  --service-rate SERVICE_RATE
                        Service rate (default: 1.0)
  --duration DURATION   Simulation duration (default: 480)
  --seed SEED           Random seed (default: 42)
  --skip-setup          Skip environment setup (use existing venvs)
```

## Common Use Cases

### Test with higher utilization:
```bash
python compare_all_methods.py --lambda-rate 0.95
```

### Quick test with shorter duration:
```bash
python compare_all_methods.py --duration 100
```

### Test reproducibility with different seed:
```bash
python compare_all_methods.py --seed 123
```

### Re-run without reinstalling:
```bash
python compare_all_methods.py --skip-setup
```

## Troubleshooting

### If uv is not installed:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env  # Add uv to PATH
```

### If simulations fail:
Check that each method's script exists:
```bash
ls -la method-*/mm1*.py
```

### Clean up and start fresh:
```bash
rm -rf method-*/.venv
python compare_all_methods.py
```

## What Gets Compared

### Development Metrics
- **Development Time**: How long it took to implement
- **Total LOC**: Lines of code (implementation + tests + docs)
- **Execution Time**: How fast the simulation runs

### Simulation Results
- **Total Arrivals**: Number of customers that arrived
- **Total Served**: Number of customers that completed service
- **Avg Wait Time**: Average time customers waited in queue
- **Avg Queue Length**: Average number of customers in queue
- **Server Utilization**: Percentage of time server was busy

## Expected Results

All 4 methods should produce **identical or very similar** simulation results because they:
- Use the same random seed (42)
- Use the same parameters (λ=0.8, μ=1.0, duration=480)
- Implement the same M/M/1 queue model

Slight variations (<1%) are normal due to implementation differences.

## Why Use This Script?

1. **Verify All Implementations Work**: Quick health check
2. **Compare Methodology Outcomes**: See trade-offs in action
3. **Demonstrate Research**: Show that all approaches succeed
4. **Validate Reproducibility**: Confirm same seed → same results
5. **Educational**: See 4 different implementations of same problem

## Next Steps

After running comparison:
- Read individual method documentation in each `method-X/` directory
- Run tests for methods 3 and 4: `cd method-3 && pytest`
- Review code to see implementation differences
- Check detailed reports: `EXPERIMENT_COMPLETE.md`
