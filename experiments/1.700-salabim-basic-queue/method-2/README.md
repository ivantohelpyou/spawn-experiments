# M/M/1 Queue Simulation - Method 2 (Specification-Driven)

## Overview

This implementation uses a **specification-driven** development approach where comprehensive specifications were created FIRST, then implemented with disciplined adherence to the specification document.

## Methodology

**Development Approach:** Specification-Driven

1. **Specification Phase** (~30 minutes)
   - Created comprehensive API design
   - Defined system architecture and components
   - Specified statistics collection strategy
   - Designed output format
   - Documented error handling and validation
   - Estimated implementation phases

2. **Implementation Phase** (~45 minutes)
   - Implemented against specifications
   - Used salabim Resource for server modeling
   - Built customer generation with exponential arrivals
   - Integrated comprehensive statistics collection
   - Added formatted output with theoretical comparisons

## Implementation Details

### Key Design Decisions

1. **Resource-Based Architecture**: Used `sim.Resource` instead of manual queue/server management
   - Cleaner code
   - Automatic queue management
   - Built-in waiting time tracking

2. **Component Pattern**: Followed salabim's Component pattern
   - CustomerGenerator: Continuous arrival process
   - Customer: Individual entity lifecycle
   - SimulationStats: Centralized statistics collection

3. **Statistics Collection**:
   - Per-customer waiting and service times
   - Time-weighted queue length (via Resource)
   - Server utilization tracking
   - Theoretical comparison metrics

## Files

- `SPECIFICATIONS.md` - Complete implementation specifications (504 lines)
- `mm1_simulation.py` - Main simulation implementation (470 lines)
- `requirements.txt` - Python dependencies
- `README.md` - This file
- `.venv/` - Python virtual environment

## Usage

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Running the Simulation

```bash
python mm1_simulation.py
```

### Using as Module

```python
from mm1_simulation import run_mm1_simulation

results = run_mm1_simulation(
    arrival_rate=0.8,     # λ (customers/min)
    service_rate=1.0,     # μ (customers/min)
    sim_duration=480.0,   # minutes
    random_seed=42,       # for reproducibility
    verbose=True          # print results
)

print(f"Average wait time: {results['avg_waiting_time']:.2f} minutes")
print(f"Server utilization: {results['server_utilization']*100:.1f}%")
```

## Simulation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `arrival_rate` | 0.8 | λ: Customer arrivals per minute |
| `service_rate` | 1.0 | μ: Customers served per minute |
| `sim_duration` | 480.0 | Simulation time (minutes) |
| `random_seed` | 42 | Random seed for reproducibility |
| `verbose` | True | Print formatted results |

## Output Metrics

The simulation collects and reports:

- **Performance Metrics**:
  - Total customers arrived
  - Total customers served
  - Customers remaining in system

- **Queue Statistics**:
  - Average waiting time
  - Average queue length (time-weighted)
  - Maximum queue length

- **Server Statistics**:
  - Server utilization
  - Idle time percentage
  - Average service time

- **Theoretical Comparison**:
  - Expected queue length (L = ρ/(1-ρ))
  - Expected wait time (W = 1/(μ-λ))
  - Expected utilization (ρ = λ/μ)

## Parameter Validation

The simulation validates:
- All rates must be positive
- Simulation duration must be positive
- Random seed must be non-negative
- **Warns if ρ ≥ 1.0** (unstable system)

## Example Output

See `output_example.txt` for sample simulation results.

## Development Statistics

- **Specification time**: ~30 minutes
- **Implementation time**: ~45 minutes
- **Total development time**: ~75 minutes
- **Specification lines**: 504 lines
- **Implementation lines**: 470 lines
- **Total lines**: 974 lines

## Theoretical Background

The M/M/1 queue is characterized by:
- **M**: Markovian (exponential) inter-arrival times
- **M**: Markovian (exponential) service times
- **1**: Single server

### Key Formulas

- Traffic Intensity: ρ = λ/μ
- Average # in System: L = ρ/(1-ρ)
- Average Time in System: W = 1/(μ-λ)
- Stability Condition: ρ < 1

## Advantages of Specification-Driven Approach

1. **Clear Requirements**: All functionality specified upfront
2. **API Design**: Interface designed before implementation
3. **Implementation Guidance**: Detailed phases and estimates
4. **Quality Focus**: Validation and error handling pre-planned
5. **Documentation**: Specifications serve as primary documentation

## Comparison to Other Methods

This implementation can be compared to:
- Method 1: Immediate Implementation (code-first)
- Method 3: Test-Driven Development (tests-first)
- Method 4: Adaptive/Iterative (evolving approach)

Each method has tradeoffs in terms of:
- Development speed
- Code quality
- Documentation thoroughness
- Flexibility to change

## License

Experiment code for spawn-experiments repository.
