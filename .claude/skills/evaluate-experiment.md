# Skill: evaluate-experiment

Score and compare all 4 methodology implementations using spawn-experiments rubric.

## Usage

```
/evaluate-experiment <experiment-id>
```

**Example**: `/evaluate-experiment 1.625`

## What This Skill Does

Evaluates all 4 implementations against the standard 100-point rubric and creates comprehensive EXPERIMENT_REPORT.md with:
- Final scores and rankings
- Detailed scoring breakdown
- Code metrics comparison
- Prediction validation (V4 framework)
- Pattern validation
- Key findings

## Evaluation Rubric (100 Points)

### Functionality (40 points)
- **Core API Coverage (15 pts)**: All required functions implemented
- **Error Handling (10 pts)**: Input validation, clear error messages
- **Edge Cases (10 pts)**: Handles edge cases gracefully
- **API Consistency (5 pts)**: Uniform interface, predictable behavior

### Code Quality (30 points)
- **Readability (10 pts)**: Clear code, good naming, proper structure
- **Design (10 pts)**: Clean abstractions, separation of concerns
- **No Over-Engineering (5 pts)**: Appropriate complexity for task
- **Conventions (5 pts)**: PEP 8, consistent style

### Documentation (15 points)
- **Module Documentation (5 pts)**: Clear purpose and usage
- **Method Documentation (5 pts)**: All public methods documented
- **Examples (5 pts)**: Usage examples provided

### Testing (15 points)
- **Test Coverage (10 pts)**: Strategic/comprehensive coverage
- **Test Quality (5 pts)**: Good assertions, edge case testing

## Instructions

When this skill is invoked:

1. **Read all implementations**:
   - `method-1/{main_file}.py` and tests
   - `method-2/{main_file}.py` and tests
   - `method-3/{main_file}.py` and tests
   - `method-4/{main_file}.py` and tests

2. **Read summary documents**:
   - `method-1/SUMMARY.txt` (if exists)
   - `method-2/IMPLEMENTATION_SUMMARY.txt` (if exists)
   - `method-3/IMPLEMENTATION_SUMMARY.md` (if exists)
   - `method-4/IMPLEMENTATION_SUMMARY.md` (if exists)

3. **Collect metrics** for each method:
   - Lines of code (implementation)
   - Lines of tests
   - Number of tests
   - Test pass rate
   - Development time (from TIMING_DATA.txt)
   - Documentation completeness

4. **Score each method** (0-100) using rubric above:
   - Functionality /40
   - Code Quality /30
   - Documentation /15
   - Testing /15

5. **Calculate rankings**:
   - Rank 1-4 (highest score wins)
   - Note ties (if any)

6. **Read PREDICTIONS.md** (now safe to reference):
   - Extract predicted winner
   - Extract predicted scores
   - Extract predicted rankings
   - Extract predicted code sizes
   - Extract confidence levels

7. **Validate predictions**:
   - Compare actual vs predicted winner
   - Compare actual vs predicted scores (calculate error %)
   - Compare actual vs predicted rankings
   - Compare actual vs predicted code sizes
   - Document prediction accuracy

8. **Identify patterns**:
   - Check if results match known patterns (ROBUST, etc.)
   - Note any deviations from expected behavior
   - Assess if findings strengthen/challenge existing patterns

9. **Create EXPERIMENT_REPORT.md**:

   **Structure**:
   ```markdown
   # Experiment {id}: {title}

   ## Executive Summary
   - Winner: Method X - Score/100
   - Key Finding: [main result]
   - Development times: [summary]
   - Pattern validation: [ROBUST confirmed, etc.]

   ## Final Scores
   [Table with scores, ranks, metrics]

   ## Detailed Scoring Breakdown
   ### Method 1: [score/100]
   - Functionality: X/40
   - Code Quality: X/30
   - Documentation: X/15
   - Testing: X/15
   [Strengths/Weaknesses]

   [Repeat for Methods 2-4]

   ## Code Size Comparison
   [Table comparing LOC]

   ## Test Coverage Comparison
   [Table comparing test metrics]

   ## Development Time Comparison
   [Table comparing timing]

   ## Prediction Validation
   ### Winner Prediction: [✓/✗]
   - Predicted: Method X
   - Actual: Method Y

   ### Score Predictions: [accuracy %]
   [Comparison table]

   ### Rankings Prediction: [✓/✗]
   [Comparison]

   ### Code Size Predictions: [accuracy]
   [Comparison]

   ## Pattern Validation
   [ROBUST → VERY STRONG?, etc.]

   ## Key Findings
   [Numbered findings with evidence]

   ## Lessons Learned
   [Insights from experiment]

   ## Recommendations
   [Actionable recommendations]

   ## Next Steps
   [What this unlocks, future experiments]

   ## Conclusion
   [Summary and status]
   ```

10. **Output summary**:
    ```
    Evaluation complete for experiment {id}!

    Winner: Method {X} - {score}/100

    Final Rankings:
    1. Method {X}: {score}/100
    2. Method {Y}: {score}/100
    3. Method {Z}: {score}/100
    4. Method {W}: {score}/100

    Prediction Accuracy:
    - Winner: [✓/✗]
    - Scores: [X/4 exact, Y/4 close]
    - Rankings: [✓/✗]

    Pattern Status: [ROBUST confirmed, etc.]

    Created: experiments/{id}/EXPERIMENT_REPORT.md

    Next: Review report and commit results
    ```

## Scoring Guidelines

### Functionality Points
- 15/15 Core API: All functions working perfectly
- 12-14: Most functions working, minor gaps
- 9-11: Basic functionality, some missing
- <9: Significant functionality gaps

### Error Handling Points
- 10/10: Comprehensive validation, excellent messages
- 7-9: Good validation, clear errors
- 4-6: Basic validation, simple errors
- <4: Minimal or poor error handling

### Code Quality - Over-Engineering Penalty
- If code is >2X expected size: -3 to -5 points
- If code is >5X expected size: -5 points (floor at 1/5)

### Testing - Strategic vs Uniform
- Strategic testing (Method 4): High score for targeted coverage
- Uniform testing (Method 3): High score for comprehensive coverage
- Over-testing: No penalty (comprehensive is good)
- Under-testing: Penalty based on gaps

## Important Notes

- Be objective and consistent across methods
- Use existing experiment reports as calibration
- Method 4 typically scores 92-98 for library wrappers (ROBUST pattern)
- Method 2 typically over-engineers (lower "No Over-Engineering" score)
- Document evidence for all scores
- Prediction validation is critical for V4 framework
