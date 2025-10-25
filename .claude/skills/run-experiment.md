# Skill: run-experiment

Execute all 4 methodologies in parallel for a spawn-experiments experiment.

## Usage

```
/run-experiment <experiment-id>
```

**Example**: `/run-experiment 1.625`

## What This Skill Does

Launches all 4 methodology implementations in parallel using Task agents, following spawn-experiments parallel execution pattern.

## Prerequisites

Before running this skill, ensure:
- ✓ `TASK_SPECIFICATION.md` is complete
- ✓ `PREDICTIONS.md` is complete (V4 framework requirement)
- ✓ `EXECUTION_PLAN.md` is ready
- ✓ Research question is clear

## Instructions

When this skill is invoked:

1. **Validate prerequisites**:
   - Check that `experiments/{id}/TASK_SPECIFICATION.md` exists
   - Check that `experiments/{id}/PREDICTIONS.md` exists
   - Warn if predictions are incomplete (V4 requirement)

2. **Read context**:
   - Read TASK_SPECIFICATION.md for requirements
   - Note the library/API being wrapped
   - Note core functions to implement

3. **Launch all 4 methods in parallel** (single message with 4 Task calls):

   **Method 1 (Immediate Implementation)**:
   ```
   Task: Create {library} wrapper using Method 1 (Immediate Implementation)

   Specification: Read experiments/{id}/TASK_SPECIFICATION.md

   Approach:
   - Write code directly without detailed planning
   - Implement core functions quickly
   - Add basic error handling
   - Write basic tests
   - Get it working fast

   Deliverables in experiments/{id}/method-1/:
   - {main_file}.py (implementation)
   - test_{main_file}.py (basic tests)
   - README.md (minimal usage)

   Target: Fast working code, don't over-engineer

   Return: Timing info and summary
   ```

   **Method 2 (Specification-Driven)**:
   ```
   Task: Create {library} wrapper using Method 2 (Specification-Driven)

   Specification: Read experiments/{id}/TASK_SPECIFICATION.md

   Approach:
   1. Write comprehensive SPECIFICATION.md FIRST
   2. Define all classes, methods, exceptions
   3. Document all edge cases and validation
   4. THEN implement according to spec
   5. Write tests based on specification

   Deliverables in experiments/{id}/method-2/:
   - SPECIFICATION.md (detailed design - write THIS first)
   - {main_file}.py (implementation)
   - test_{main_file}.py (comprehensive tests)
   - README.md (usage guide)

   Target: Comprehensive specification, then implement

   Return: Timing info and summary
   ```

   **Method 3 (Pure TDD)**:
   ```
   Task: Create {library} wrapper using Method 3 (Pure TDD)

   Specification: Read experiments/{id}/TASK_SPECIFICATION.md

   Approach:
   1. Write failing tests FIRST (RED)
   2. Write minimal code to pass tests (GREEN)
   3. Refactor for quality (REFACTOR)
   4. Repeat for each function

   Deliverables in experiments/{id}/method-3/:
   - test_{main_file}.py (write THIS first - comprehensive)
   - {main_file}.py (implement to pass tests)
   - README.md (usage guide)

   Target: Tests first, implementation second, clean code

   Return: Timing info and summary
   ```

   **Method 4 (Adaptive TDD)**:
   ```
   Task: Create {library} wrapper using Method 4 (Adaptive TDD)

   Specification: Read experiments/{id}/TASK_SPECIFICATION.md

   Approach:
   1. Identify HIGH-RISK areas (convergence, validation, edge cases)
   2. Write STRATEGIC tests FIRST for high-risk areas
   3. Implement with focus on error handling
   4. Adaptive: MORE tests where risk is HIGHER

   Strategic Testing Priorities:
   - HIGH RISK: Input validation, convergence, edge cases
   - MEDIUM RISK: Type flexibility, boundary conditions
   - LOW RISK: Basic correctness (trust library)

   Deliverables in experiments/{id}/method-4/:
   - test_{main_file}.py (strategic tests, high-risk focus)
   - {main_file}.py (clean implementation, excellent errors)
   - README.md (usage guide with examples)

   Target: Strategic testing, optimal balance

   Return: Timing info and summary
   ```

4. **Monitor execution**:
   - Wait for all 4 Task agents to complete
   - Collect timing information from each
   - Note any failures or issues

5. **Create summary**:
   ```
   ✓ Method 1 complete: {time} - {summary}
   ✓ Method 2 complete: {time} - {summary}
   ✓ Method 3 complete: {time} - {summary}
   ✓ Method 4 complete: {time} - {summary}

   Next steps:
   1. Review all implementations
   2. Run: /evaluate-experiment {id}
   3. Compare results to PREDICTIONS.md
   ```

6. **Save timing data**:
   Create `experiments/{id}/TIMING_DATA.txt` with:
   - Method 1: {time}
   - Method 2: {time}
   - Method 3: {time}
   - Method 4: {time}

## Important Notes

- **MUST run all 4 in parallel** (single message, 4 Task calls)
- Do NOT run methods sequentially
- Do NOT reference PREDICTIONS.md during execution
- Agent outputs should be trusted (they handle library installation, testing, etc.)
- Timing data is critical for evaluation

## Example Output

```
Launching all 4 methodologies in parallel for experiment 1.625...

● Task(Method 1: Immediate Implementation)
  ⎿  Done (25 tool uses · 35.2k tokens · 4m 12s)

● Task(Method 2: Specification-Driven)
  ⎿  Done (30 tool uses · 58.4k tokens · 7m 23s)

● Task(Method 3: Pure TDD)
  ⎿  Done (42 tool uses · 72.1k tokens · 8m 15s)

● Task(Method 4: Adaptive TDD)
  ⎿  Done (28 tool uses · 46.3k tokens · 5m 47s)

All 4 methodologies complete!

Timing Summary:
- Method 1: 4.2 minutes
- Method 2: 7.4 minutes
- Method 3: 8.3 minutes
- Method 4: 5.8 minutes ✓ Fastest

Next: /evaluate-experiment 1.625
```

## Error Handling

If any Task agent fails:
- Note which method failed
- Capture error details
- Continue with other methods
- Report failures in summary
- Can retry failed method individually
