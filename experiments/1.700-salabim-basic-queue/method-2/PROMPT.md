# Method 2: Specification-Driven - M/M/1 Queue Simulation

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

Follow a realistic specification-driven workflow with human oversight.

## PROCESS:
1. Create comprehensive implementation specifications
2. [HUMAN REVIEW CHECKPOINT - specifications will be reviewed/edited]
3. Implement against approved specifications with quality discipline

## CONSTRAINTS:
- You may not use the web for this project
- Use only standard library (plus salabim: `pip install salabim`)
- Work from your existing knowledge

## DIRECTORY STRUCTURE:
Create your implementation in:
```
experiments/1.700-salabim-basic-queue/method-2/
```

## BRANCH ISOLATION:
```bash
git checkout -b exp-1700-specification
```

## PYTHON ENVIRONMENT:
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
pip install salabim
```

## ATOMIC COMMIT PROTOCOL:
Track your progress with git commits:
```bash
git add -A && git commit -m "Specs: salabim API design documented"
git add -A && git commit -m "Specs: Statistics collection strategy"
git add -A && git commit -m "Impl: Core simulation structure"
git add -A && git commit -m "Impl: Statistics and output formatting"
git add -A && git commit -m "COMPLETE: All requirements met"
```

Technology: Python 3.8+, salabim
Show all work including commits.
