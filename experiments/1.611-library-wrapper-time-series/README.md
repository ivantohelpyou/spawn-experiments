# Experiment 1.611: Library Wrapper - Time Series (Prophet)

**Date**: 2025-10-12
**Status**: In Progress
**Framework**: V4 (with Predictions)
**Purpose**: Strengthen library wrapper methodology pattern (PROVISIONAL → ROBUST)

---

## Research Question

Does Method 4 (Adaptive TDD) continue to be the optimal methodology for library wrappers when applied to time series forecasting libraries?

---

## Context

### From Experiment 1.610

**Established pattern**:
- ✅ Method 4 (Adaptive TDD) won both FastText (92/100) and sklearn (94/100)
- ✅ Simple APIs harder to wrap (need defensive error handling)
- ❌ Method 2 over-engineered by 5-6X
- ❌ Method 1 had 50% failure rate

**Current confidence**: PROVISIONAL (N=2 libraries)
**Target confidence**: ROBUST (N=3-5 libraries)

### Why Prophet?

1. **Different domain**: Time series forecasting vs text classification
2. **Different API complexity**: Prophet has moderate complexity (between FastText and sklearn)
3. **Common in spawn-solutions**: Time series is a frequent use case (1.073-time-series-libraries)
4. **Tests generalization**: Does Method 4 pattern hold across different library types?

---

## Hypothesis

**Primary**: Method 4 (Adaptive TDD) will win again, scoring 90-95/100

**Secondary hypotheses**:
1. Prophet's moderate complexity won't favor Method 2 (like sklearn didn't)
2. Method 1 will work (no NaN issues like FastText) but lack production quality
3. Development time will be 1-2 minutes for Task agents (consistent with 1.610)
4. Code size: 200-300 lines for Method 4 (similar to 1.610 pattern)

---

## Experiment Design

### Test Matrix: 4 Implementations

- **Method 1**: Immediate Implementation (manual, baseline)
- **Method 2**: Specification-Driven Development (Task agent)
- **Method 3**: Test-Driven Development (Task agent)
- **Method 4**: Adaptive TDD (Task agent)

### Target Library: Prophet

**Why Prophet?**
- Popular time series library (Facebook/Meta)
- Clean API: `Prophet().fit(df).predict(future_df)`
- Handles seasonality, holidays, trends automatically
- Different from text processing (tests pattern generalization)

### Success Criteria

1. **Functionality**: All 4 implementations work (train, predict, save/load)
2. **Quality**: Method 4 scores 90-95/100 (consistent with 1.610)
3. **Pattern confirmation**: Method 4 > Method 3 > Method 2 ≥ Method 1
4. **Development time**: Task agents complete in 1-3 minutes

---

## Evaluation Rubric (100 points)

Same as 1.610:

- **Functionality (40 pts)**: Core API, error handling, edge cases, consistency
- **Code Quality (30 pts)**: Readability, design, no over-engineering, conventions
- **Documentation (15 pts)**: Module docs, method docs, examples
- **Testing (15 pts)**: Coverage, quality

---

## Connection to spawn-solutions

**Directly supports**: 1.073-time-series-libraries

This experiment validates the library wrapper methodology for time series domain, enabling Model Citizen Developer cookbook patterns for:
- Prophet wrappers
- Time series forecasting tools
- Seasonal decomposition wrappers
- ARIMA/SARIMA wrappers

---

## Timeline

1. **Documentation** (30 min): README, TASK_SPEC, PREDICTIONS, EXECUTION_PLAN
2. **Method 1** (30 min): Manual implementation baseline
3. **Methods 2-4** (15 min): Parallel Task agent execution
4. **Evaluation** (60 min): Functional testing, quality scoring, comparison
5. **Report** (30 min): EXPERIMENT_REPORT.md, update taxonomy

**Total**: ~2.5 hours

---

## Predictions (V4 Framework)

See `PREDICTIONS.md` for detailed predictions made BEFORE execution to detect biases.

**Key predictions**:
- Method 4 will score 90-95/100
- Method 2 will over-engineer by 3-5X
- Development time: 1-2 minutes per Task agent
- Prophet complexity will NOT favor Method 2 over Method 4

---

## Files

- `README.md` - This file
- `TASK_SPECIFICATION.md` - Implementation requirements
- `PREDICTIONS.md` - Pre-experiment predictions (V4)
- `EXECUTION_PLAN.md` - Detailed execution steps
- `method-1-prophet/` - Method 1 implementation
- `method-2-prophet/` - Method 2 implementation
- `method-3-prophet/` - Method 3 implementation
- `method-4-prophet/` - Method 4 implementation
- `test_all_implementations.py` - Functional test suite
- `EXPERIMENT_REPORT.md` - Final results (after completion)

---

**Status**: Ready to execute
**Next**: Write TASK_SPECIFICATION.md and PREDICTIONS.md
