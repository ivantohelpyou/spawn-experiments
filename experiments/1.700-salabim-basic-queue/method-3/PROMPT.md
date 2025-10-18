# Method 3: Test-First Development - M/M/1 Queue Simulation

Build an M/M/1 queue simulation using Python and salabim using strict TDD.

## REQUIREMENTS (Baseline Specification):

See ../TASK_SPECIFICATION.md for complete requirements.

**Core Task**: Build a basic M/M/1 queue simulation that:
- Uses salabim discrete event simulation library
- Simulates customers arriving (exponential inter-arrival times, λ=0.8/min)
- Single server with exponential service times (μ=1.0/min)
- Collects statistics: total customers, avg waiting time, avg queue length, server utilization, max queue length
- Runs for configurable duration (default: 480 minutes)
- Displays results in clear format with theoretical validation

Follow Red-Green-Refactor with atomic commits - natural constraint mechanism.

## CONSTRAINTS:
- You may not use the web for this project
- Use only standard library (plus salabim: `pip install salabim`)
- Work from your existing knowledge

## DIRECTORY STRUCTURE:
Create your implementation in:
```
experiments/1.700-salabim-basic-queue/method-3/
```

## BRANCH ISOLATION:
```bash
git checkout -b exp-1700-tdd
```

## PYTHON ENVIRONMENT:
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
pip install salabim pytest
```

## ATOMIC COMMIT PROTOCOL:
```bash
git add -A && git commit -m "Test: [feature] - RED"  # after writing failing test
git add -A && git commit -m "Impl: [feature] - GREEN"  # after making test pass
git add -A && git commit -m "Refactor: [improvement]"  # if refactoring
git add -A && git commit -m "COMPLETE: All tests passing"
```

Each test cycle should be a separate commit.
This creates a clear TDD history.

Technology: Python 3.8+, salabim, pytest
Show all work including commits.
