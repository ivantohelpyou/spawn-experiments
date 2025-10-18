# Method 1: Immediate Implementation - M/M/1 Queue Simulation

Build an M/M/1 queue simulation using Python and salabim.

## REQUIREMENTS (Baseline Specification):

See ../TASK_SPECIFICATION.md for complete requirements.

**Core Task**: Build a basic M/M/1 queue simulation that:
- Uses salabim discrete event simulation library
- Simulates customers arriving (exponential inter-arrival times, λ=0.8/min)
- Single server with exponential service times (μ=1.0/min)
- Collects statistics: total customers, avg waiting time, avg queue length, server utilization, max queue length
- Runs for configurable duration (default: 480 minutes)
- Displays results in clear format with theoretical validation

Start coding immediately with minimal planning. Focus on getting something working quickly.

## CONSTRAINTS:
- You may not use the web for this project
- Use only standard library (plus salabim: `pip install salabim`)
- Work from your existing knowledge

## DIRECTORY STRUCTURE:
Create your implementation in:
```
experiments/1.700-salabim-basic-queue/method-1/
```

## BRANCH ISOLATION:
```bash
git checkout -b exp-1700-immediate
```

## PYTHON ENVIRONMENT:
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
pip install salabim
```

## ATOMIC COMMIT PROTOCOL:
Commit your progress frequently:
```bash
git add -A && git commit -m "Initial: Starting implementation"
git add -A && git commit -m "Core: Basic simulation working"
git add -A && git commit -m "Stats: Statistics collection added"
git add -A && git commit -m "COMPLETE: Working M/M/1 simulation"
```

Commit every 2-3 minutes or when you complete any working functionality.

Technology: Python 3.8+, salabim
Show all work including commits.
