# Skill: quick-compare

Quick comparison of methodology outputs for a spawn-experiments experiment.

## Usage

```
/quick-compare <experiment-id>
```

**Example**: `/quick-compare 1.625`

## What This Skill Does

Provides fast, at-a-glance comparison of all 4 methodology implementations without full evaluation. Useful for:
- Quick sanity check after execution
- Identifying obvious issues
- Getting preliminary metrics before full evaluation
- Spotting anomalies

## Instructions

When this skill is invoked:

1. **Locate experiment directory**:
   - Verify `experiments/{id}/` exists
   - Check that all 4 method directories exist

2. **Gather quick metrics** for each method:

   For each of `method-{1,2,3,4}/`:

   **Code metrics**:
   - Count lines in main implementation file
   - Count lines in test file
   - Count number of test functions (grep for "def test_")
   - Check if README exists
   - Check if additional docs exist (SPECIFICATION.md, etc.)

   **Test results** (if available):
   - Look for test output or summary
   - Pass/fail status
   - Execution time

   **Timing** (if available):
   - Read from TIMING_DATA.txt or summaries
   - Note development time

3. **Create comparison table**:

   ```
   QUICK COMPARISON: Experiment {id}
   ═══════════════════════════════════════════════════════════════

   METHOD COMPARISON

   | Metric              | M1    | M2     | M3    | M4    |
   |---------------------|-------|--------|-------|-------|
   | Implementation LOC  | {n}   | {n}    | {n}   | {n}   |
   | Test LOC            | {n}   | {n}    | {n}   | {n}   |
   | Total LOC           | {n}   | {n}    | {n}   | {n}   |
   | Number of Tests     | {n}   | {n}    | {n}   | {n}   |
   | Tests Passing       | {n/n} | {n/n}  | {n/n} | {n/n} |
   | Dev Time            | {t}   | {t}    | {t}   | {t}   |
   | Has README          | {✓/✗} | {✓/✗}  | {✓/✗} | {✓/✗} |
   | Has Spec/Design     | {✗}   | {✓/✗}  | {✗}   | {✗}   |

   CODE SIZE RATIOS (relative to Method 4)
   - Method 1: {ratio}X
   - Method 2: {ratio}X {⚠️ if >2X}
   - Method 3: {ratio}X
   - Method 4: 1.0X (baseline)

   PRELIMINARY OBSERVATIONS
   - Fastest implementation: Method {X} ({time})
   - Most code: Method {X} ({LOC} lines)
   - Most tests: Method {X} ({n} tests)
   - Potential over-engineering: {Yes/No} (Method {X})

   STATUS
   ✓ All methods completed: {Yes/No}
   ✓ All tests passing: {Yes/No}
   ⚠️ Issues detected: {list if any}

   NEXT STEPS
   - Full evaluation: /evaluate-experiment {id}
   - Create report: Review implementations in detail
   ```

4. **Flag anomalies**:

   Check for:
   - **Extreme code size differences** (>5X between methods)
   - **Test failures** (any method with failing tests)
   - **Missing files** (expected files not present)
   - **Zero tests** (test file exists but no tests)
   - **Timing anomalies** (unusually fast/slow for method type)

   If anomalies found:
   ```
   ⚠️ ANOMALIES DETECTED

   1. {Issue description}
      - Method {X}
      - Expected: {expected}
      - Actual: {actual}
      - Action: {suggested action}
   ```

5. **Provide quick insights**:

   Based on patterns from previous experiments:

   ```
   PATTERN CHECK

   Expected patterns (based on previous experiments):
   - Method 4 should be fastest: {✓/✗} {actual result}
   - Method 2 typically has most code: {✓/✗} {actual result}
   - Method 3 typically has most tests: {✓/✗} {actual result}
   - All tests should pass: {✓/✗} {actual result}

   Deviation from expected patterns: {Yes/No}
   {If yes, list deviations}
   ```

6. **Output file sizes**:

   ```
   FILE LISTING

   Method 1:
   - {filename}: {size} ({LOC} lines)
   - {filename}: {size} ({LOC} lines)

   Method 2:
   - {filename}: {size} ({LOC} lines)
   - {filename}: {size} ({LOC} lines)
   - {filename}: {size} ({LOC} lines) {← SPECIFICATION}

   [etc.]
   ```

7. **Summary output**:
   ```
   ═══════════════════════════════════════════════════════════════

   Quick comparison complete!

   Ready for full evaluation: {Yes/No}
   {If No, list what's missing/broken}

   Next: /evaluate-experiment {id}
   ═══════════════════════════════════════════════════════════════
   ```

## Quick Metrics Reference

### Lines of Code (LOC)
```bash
wc -l {file}.py | awk '{print $1}'
```

### Count Tests
```bash
grep -c "def test_" test_{file}.py
```

### File Size
```bash
ls -lh {file} | awk '{print $5}'
```

### Find all Python files
```bash
find method-{n}/ -name "*.py" -type f
```

## Expected Patterns (for sanity check)

### Library Wrappers (1.6XX series)
- Method 1: 150-250 lines total
- Method 2: 400-700 lines total (2-3X bloat)
- Method 3: 300-500 lines total
- Method 4: 200-350 lines total ✓ Optimal
- Tests: M3 ≥ M4 > M2 > M1
- Time: M4 fastest (1-6 min)

### LLM Integration (1.6XX poetry)
- Method 1: Variable (50-300 lines)
- Method 2: Large (500-800 lines)
- Method 3: Moderate (250-400 lines)
- Method 4: Moderate (250-400 lines)
- Winner varies by task type

### Validators (1.5XX)
- Method 1: 50-150 lines
- Method 2: Often over-engineered (500+ lines)
- Method 3: Clean (100-200 lines)
- Method 4: Optimal (100-200 lines)

## Important Notes

- This is NOT a full evaluation (use /evaluate-experiment for that)
- Quick comparison focuses on observable metrics
- Does not assign scores
- Does not validate predictions
- Useful for catching issues early
- Fast execution (<1 minute)

## Use Cases

**Use quick-compare when**:
- Just finished running all 4 methods
- Want to verify all implementations exist
- Need quick sanity check before evaluation
- Checking for obvious anomalies
- Presenting preliminary results

**Use evaluate-experiment when**:
- Ready for full scoring (100-point rubric)
- Need detailed quality assessment
- Want prediction validation
- Creating final EXPERIMENT_REPORT.md
