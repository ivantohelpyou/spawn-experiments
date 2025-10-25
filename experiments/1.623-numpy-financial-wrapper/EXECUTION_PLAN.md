# Execution Plan: Experiment 1.623

**Date**: 2025-10-24
**Framework**: V4 (with Predictions and Accountability)

---

## Pre-Execution Checklist

- [x] README.md written
- [x] TASK_SPECIFICATION.md written
- [x] PREDICTIONS.md written (completed BEFORE implementation)
- [x] EXECUTION_PLAN.md written (this file)
- [ ] Directory structure created
- [ ] Git branch created (optional)

---

## Phase 1: Method 1 - Immediate Implementation (Manual)

**Duration**: 20 minutes
**Approach**: Write code directly without detailed planning

### Steps

1. Create `method-1/financial_calculator.py`
2. Implement `FinancialCalculator` class with core methods:
   - `npv(rate, cashflows)`
   - `irr(cashflows)`
   - `pmt(rate, nper, pv, fv=0, when='end')`
   - `fv(rate, nper, pmt, pv=0, when='end')`
   - `pv(rate, nper, pmt, fv=0, when='end')`
3. Add basic error handling (try/except)
4. Test manually with examples from TASK_SPECIFICATION.md
5. Create `method-1/test_financial_calculator.py` with basic tests
6. Record timing and observations

### Expected Output

- `financial_calculator.py` (~140-180 lines)
- `test_financial_calculator.py` (~40-60 lines)
- Working implementation (all core functions)
- Basic validation and error handling

---

## Phase 2: Method 2 - Specification-Driven Development (Task Agent)

**Duration**: 2-3 minutes (Task agent automated)
**Approach**: Generate comprehensive specification first, then implement

### Task Agent Prompt

```
Create a numpy-financial wrapper using Method 2 (Specification-Driven Development).

**TASK**: Build a FinancialCalculator class that wraps numpy-financial functions.

**SPECIFICATION**: See ../TASK_SPECIFICATION.md for complete requirements.

**METHOD 2 APPROACH**:
1. Write comprehensive specification document first
2. Define all classes, methods, exceptions
3. Document all edge cases and validation rules
4. Then implement according to specification
5. Write tests based on specification

**DELIVERABLES**:
- financial_calculator.py (implementation)
- test_financial_calculator.py (comprehensive tests)
- SPECIFICATION.md (detailed design document)
- README.md (usage guide)

**LIBRARY**: numpy-financial (install with: pip install numpy-financial)

**TARGET FILE**: experiments/1.623-numpy-financial-wrapper/method-2/financial_calculator.py
```

### Expected Output

- `SPECIFICATION.md` (detailed design)
- `financial_calculator.py` (~300-500 lines - likely over-engineered)
- `test_financial_calculator.py` (~100-200 lines)
- `README.md` (usage guide)

---

## Phase 3: Method 3 - Test-Driven Development (Task Agent)

**Duration**: 2-3 minutes (Task agent automated)
**Approach**: Write tests first, then implement to pass tests

### Task Agent Prompt

```
Create a numpy-financial wrapper using Method 3 (Pure TDD).

**TASK**: Build a FinancialCalculator class that wraps numpy-financial functions.

**SPECIFICATION**: See ../TASK_SPECIFICATION.md for complete requirements.

**METHOD 3 APPROACH (PURE TDD)**:
1. Write failing tests first (RED)
2. Write minimal code to make tests pass (GREEN)
3. Refactor for quality (REFACTOR)
4. Repeat for each function

**RED-GREEN-REFACTOR CYCLE**:
- Start with test_npv (RED → GREEN → REFACTOR)
- Then test_irr (RED → GREEN → REFACTOR)
- Then test_pmt, test_fv, test_pv, etc.
- Comprehensive edge case testing

**DELIVERABLES**:
- test_financial_calculator.py (write THIS first)
- financial_calculator.py (implement to pass tests)
- README.md (minimal usage guide)

**LIBRARY**: numpy-financial (install with: pip install numpy-financial)

**TARGET FILE**: experiments/1.623-numpy-financial-wrapper/method-3/financial_calculator.py
```

### Expected Output

- `test_financial_calculator.py` (~120-160 lines - comprehensive)
- `financial_calculator.py` (~180-220 lines - clean, well-tested)
- `README.md` (usage guide)

---

## Phase 4: Method 4 - Adaptive TDD (Task Agent)

**Duration**: 1-2 minutes (Task agent automated)
**Approach**: Strategic testing focusing on high-risk areas

### Task Agent Prompt

```
Create a numpy-financial wrapper using Method 4 (Adaptive TDD).

**TASK**: Build a FinancialCalculator class that wraps numpy-financial functions.

**SPECIFICATION**: See ../TASK_SPECIFICATION.md for complete requirements.

**METHOD 4 APPROACH (ADAPTIVE TDD)**:
1. Identify high-risk areas:
   - IRR convergence (may not have solution)
   - Zero interest rates (divide by zero)
   - Input validation (None, empty, wrong types)
   - Edge cases (negative periods, extreme values)

2. Write strategic tests FIRST for high-risk areas
3. Implement with focus on error handling
4. Test normal cases (don't over-test deterministic formulas)
5. Adaptive: More tests where risk is higher

**STRATEGIC TESTING PRIORITIES**:
- HIGH: IRR convergence, input validation, zero rates
- MEDIUM: Edge cases (negative values, extreme inputs)
- LOW: Basic formula correctness (trust numpy-financial)

**DELIVERABLES**:
- test_financial_calculator.py (strategic tests, high-risk focus)
- financial_calculator.py (clean implementation, excellent error handling)
- README.md (usage guide with examples)

**LIBRARY**: numpy-financial (install with: pip install numpy-financial)

**TARGET FILE**: experiments/1.623-numpy-financial-wrapper/method-4/financial_calculator.py
```

### Expected Output

- `test_financial_calculator.py` (~80-100 lines - strategic)
- `financial_calculator.py` (~160-200 lines - clean, robust)
- `README.md` (usage guide)

---

## Phase 5: Evaluation

**Duration**: 40 minutes

### Functional Testing

Create `test_all_implementations.py` to test all 4 implementations:

```python
"""
Test all 4 implementations with identical test cases.
"""

# Test cases
test_cases = {
    'npv': {'rate': 0.08, 'cashflows': [-1000, 300, 300, 300, 300], 'expected': 993.09},
    'irr': {'cashflows': [-1000, 300, 300, 300, 300], 'expected': 0.0779},
    'pmt': {'rate': 0.05/12, 'nper': 360, 'pv': 200000, 'expected': -1073.64},
    'fv': {'rate': 0.07, 'nper': 10, 'pmt': -1000, 'pv': 0, 'expected': 13816.45},
    'pv': {'rate': 0.05, 'nper': 10, 'pmt': -100, 'expected': 772.17},
}

# Edge cases
edge_cases = {
    'empty_cashflows': Should raise ValueError,
    'single_cashflow': Should raise ValueError,
    'no_irr_solution': Should raise ValueError,
    'zero_rate': Should handle gracefully,
    'negative_periods': Should raise ValueError,
}
```

### Scoring (100 points total)

#### Functionality (40 points)

**Core API Coverage (15 pts)**:
- 15 pts: All 8 functions (npv, irr, mirr, pmt, fv, pv, nper, rate)
- 12 pts: 6-7 functions (core set complete)
- 9 pts: 4-5 functions (basic set)
- 5 pts: 2-3 functions (minimal)

**Error Handling (10 pts)**:
- 10 pts: Comprehensive validation, clear error messages
- 7 pts: Good validation, decent error messages
- 4 pts: Basic validation, generic errors
- 1 pt: Minimal or no validation

**Edge Cases (10 pts)**:
- 10 pts: Handles all edge cases (empty, single value, zero rate, no IRR solution, etc.)
- 7 pts: Handles most edge cases (1-2 missing)
- 4 pts: Handles some edge cases (several missing)
- 1 pt: Minimal edge case handling

**API Consistency (5 pts)**:
- 5 pts: Clean, intuitive, consistent interface
- 3 pts: Mostly consistent, minor quirks
- 1 pt: Inconsistent or confusing API

#### Code Quality (30 points)

**Readability (10 pts)**:
- 10 pts: Excellent naming, structure, clarity
- 7 pts: Good readability, minor issues
- 4 pts: Acceptable, some confusing parts
- 1 pt: Hard to read

**Design (10 pts)**:
- 10 pts: Clean abstractions, well-organized
- 7 pts: Good design, minor issues
- 4 pts: Acceptable design, some problems
- 1 pt: Poor design

**No Over-Engineering (5 pts)**:
- 5 pts: Appropriate complexity for task
- 3 pts: Slightly over-engineered
- 1 pt: Significantly over-engineered
- 0 pts: Excessive over-engineering

**Conventions (5 pts)**:
- 5 pts: Follows PEP 8, consistent style
- 3 pts: Mostly follows conventions
- 1 pt: Inconsistent style

#### Documentation (15 points)

**Module Documentation (5 pts)**:
- 5 pts: Clear purpose, usage, examples
- 3 pts: Basic documentation
- 1 pt: Minimal docs

**Method Documentation (5 pts)**:
- 5 pts: All methods documented with examples
- 3 pts: Most methods documented
- 1 pt: Minimal method docs

**Examples (5 pts)**:
- 5 pts: Comprehensive usage examples
- 3 pts: Basic examples
- 1 pt: Minimal or no examples

#### Testing (15 points)

**Test Coverage (10 pts)**:
- 10 pts: Strategic coverage of high-risk areas
- 7 pts: Good coverage, some gaps
- 4 pts: Basic coverage
- 1 pt: Minimal tests

**Test Quality (5 pts)**:
- 5 pts: Good assertions, edge cases, clear tests
- 3 pts: Adequate test quality
- 1 pt: Poor test quality

### Metrics to Collect

1. **Code size** (lines): Implementation + tests
2. **Development time**: Recorded for each method
3. **Test coverage**: Run pytest --cov
4. **Functional correctness**: All test cases pass?
5. **Error handling quality**: How many edge cases handled?
6. **Documentation completeness**: README + docstrings present?

---

## Phase 6: Comparison and Reporting

**Duration**: 20 minutes

### Comparison Analysis

Create comparison table:

| Metric | Method 1 | Method 2 | Method 3 | Method 4 |
|--------|----------|----------|----------|----------|
| Score | ? | ? | ? | ? |
| Code (LOC) | ? | ? | ? | ? |
| Tests (LOC) | ? | ? | ? | ? |
| Dev Time | ? | ? | ? | ? |
| Coverage | ? | ? | ? | ? |

### Write EXPERIMENT_REPORT.md

Structure:
1. Executive Summary (winner, scores, key findings)
2. Methodology Comparison (detailed scores)
3. Code Quality Analysis (with examples)
4. Prediction Validation (compare to PREDICTIONS.md)
5. Pattern Validation (ROBUST → VERY STRONG?)
6. Lessons Learned
7. Recommendations

### Update Findings (if applicable)

If this experiment strengthens or challenges existing findings:
- Update `findings/` directory
- Update ROBUST confidence level (N=4 → N=5)
- Document any surprises or invalidated predictions

---

## Timeline Summary

| Phase | Duration | Type |
|-------|----------|------|
| Documentation | COMPLETE | Manual |
| Method 1 | 20 min | Manual |
| Method 2 | 2-3 min | Task agent |
| Method 3 | 2-3 min | Task agent |
| Method 4 | 1-2 min | Task agent |
| Evaluation | 40 min | Manual |
| Report | 20 min | Manual |
| **TOTAL** | ~90 min | - |

---

## Post-Experiment

1. Commit all code to git
2. Update docs/EXPERIMENT_INDEX.md
3. Update docs/NEXT_EXPERIMENTS_CHECKLIST.md (mark 1.623 complete)
4. Update findings if pattern strengthened
5. Update UNLOCKED_COMPONENTS_MAP.md (confirm 4.1 NPV/IRR Calculator ready)

---

**Status**: Execution plan complete
**Next**: Execute phases in order
**Remember**: Do NOT reference PREDICTIONS.md during implementation - only during evaluation
