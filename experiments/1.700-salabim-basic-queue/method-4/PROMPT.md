# Method 4: Adaptive TDD - M/M/1 Queue Simulation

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

Use FULL TDD (test everything) with ADAPTIVE VALIDATION (verify test quality strategically).

## CRITICAL: This is NOT selective testing - you must test ALL code.
The "adaptive" part is about VALIDATING your tests, not skipping them.

## TDD PROCESS (applies to ALL code):
1. RED: Write failing test
2. VALIDATE (adaptive - see below): Verify test catches bugs
3. GREEN: Write correct implementation
4. REFACTOR: Clean up

## ADAPTIVE VALIDATION (the key innovation):
Apply extra validation step when you encounter:
- Statistical correctness (compare to M/M/1 theoretical values)
- Parameter validation (ρ = λ/μ < 1.0 for stability)
- Reproducibility (same random seed → same results)
- Complex edge cases in simulation logic

## VALIDATION TECHNIQUE:
1. After writing test (RED phase)
2. Write intentionally buggy implementation
3. Run test - it MUST fail
4. If test passes buggy code → test is inadequate, fix test
5. Once test fails buggy code → write correct implementation

## WHEN TO VALIDATE:
- Statistical outputs → YES (validate against theory)
- Parameter validation → YES (test stability check)
- Simulation reproducibility → YES (critical for DES)
- Simple configuration → NO (standard TDD sufficient)

## IMPORTANT:
- You MUST write tests for ALL code (this is TDD)
- You SELECTIVELY validate test quality (this is adaptive)
- Document validation decisions in commit messages

## CONSTRAINTS:
- You may not use the web for this project
- Use only standard library (plus salabim: `pip install salabim`)
- Work from your existing knowledge

## DIRECTORY STRUCTURE:
Create your implementation in:
```
experiments/1.700-salabim-basic-queue/method-4/
```

## BRANCH ISOLATION:
```bash
git checkout -b exp-1700-adaptive-tdd
```

## PYTHON ENVIRONMENT:
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
pip install salabim pytest
```

## ATOMIC COMMIT PROTOCOL:
```bash
git add -A && git commit -m "Plan: Simulation requirements analysis"
git add -A && git commit -m "Test: [feature] test written"
git add -A && git commit -m "Impl: [feature] implementation"
git add -A && git commit -m "Validation: [area] robustness verified"  # when applicable
git add -A && git commit -m "COMPLETE: All requirements implemented"
```

Strategic efficiency through adaptive complexity matching.

Technology: Python 3.8+, salabim, pytest
Show all work including commits.
