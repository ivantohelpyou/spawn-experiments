# Execution Plan: Experiment 1.611

**Experiment**: Library Wrapper - Time Series (Prophet)
**Timeline**: ~2.5 hours
**Approach**: Parallel execution with predictions-first (V4 framework)

---

## Phase 0: Predictions (COMPLETE ✅)

**Duration**: 30 minutes

- [x] Write README.md
- [x] Write TASK_SPECIFICATION.md
- [x] Write PREDICTIONS.md (before ANY implementation)
- [x] Write EXECUTION_PLAN.md

**Output**: All predictions documented before seeing any code

---

## Phase 1: Method 1 Baseline (30 minutes)

**Goal**: Create functional Prophet wrapper manually

### Steps:

1. **Setup** (5 min)
   - Create `method-1-prophet/` directory
   - Install Prophet: `uv pip install prophet`

2. **Implementation** (20 min)
   - Write `time_series_forecaster.py`
   - Focus on core functionality
   - Minimal error handling
   - No tests

3. **Quick validation** (5 min)
   - Test with synthetic data
   - Verify basic functionality works

**Target**: 150-200 lines, functional but minimal

---

## Phase 2: Parallel Task Agent Execution (15-20 minutes)

**Goal**: Execute Methods 2-4 simultaneously using Task agents

### Preparation:

```bash
# Create directories
mkdir -p method-2-prophet method-3-prophet method-4-prophet
```

### Task Agent Prompts:

**Method 2 (Specification-Driven)**:
```
Create a Prophet time series forecaster wrapper using Specification-Driven Development.

1. Write comprehensive specification document first
2. Design class hierarchy and error handling
3. Implement with extensive documentation
4. Focus on completeness and robustness

Requirements: See ../TASK_SPECIFICATION.md
Target: Production-ready, comprehensive wrapper
```

**Method 3 (Test-Driven Development)**:
```
Create a Prophet time series forecaster wrapper using Test-Driven Development.

1. Write comprehensive test suite FIRST
2. Implement to pass all tests
3. Clean, test-driven design

Requirements: See ../TASK_SPECIFICATION.md
Target: Well-tested, clean implementation
```

**Method 4 (Adaptive TDD)**:
```
Create a Prophet time series forecaster wrapper using Adaptive TDD.

1. Identify HIGH-RISK areas for Prophet wrappers:
   - State management (predict before train)
   - DataFrame validation (missing columns, wrong types)
   - Date handling (formats, timezones)
   - Prediction edge cases (negative periods, invalid freq)
   - Save/load serialization

2. Write STRATEGIC tests for these high-risk areas only
3. Implement clean, production-ready code

Requirements: See ../TASK_SPECIFICATION.md
Target: Strategic tests, production quality, efficient development
```

### Execution:

Launch 3 Task agents in parallel:

```bash
# In spawn-experiments: experiments/1.611-library-wrapper-time-series/
# Use Task tool to launch 3 agents simultaneously
```

**Expected timing**:
- Method 2: 1.5-2 minutes
- Method 3: 2-2.5 minutes
- Method 4: 1.5-2 minutes

---

## Phase 3: Testing & Validation (30 minutes)

**Goal**: Verify all implementations work and collect metrics

### 3.1 Create Test Suite (10 min)

Write `test_all_implementations.py`:
```python
# Test each implementation:
# 1. Import and initialize
# 2. Train on synthetic data
# 3. Predict future values
# 4. Save and load model
# 5. Verify predictions consistent
```

### 3.2 Run Tests (10 min)

```bash
# Install dependencies
uv pip install prophet pandas numpy

# Run comprehensive tests
python test_all_implementations.py
```

**Expected**: 3-4 out of 4 pass (Method 1 might have edge case issues)

### 3.3 Collect Metrics (10 min)

For each implementation, record:
- Lines of code (implementation)
- Lines of tests
- Development time (from Task agent reports)
- Functional test pass/fail
- Any errors or issues

---

## Phase 4: Quality Evaluation (60 minutes)

**Goal**: Score each implementation on 100-point rubric

### 4.1 Functionality Assessment (20 min)

Test each implementation:
- Core API works (train, predict, save, load) - 10 pts
- Error handling (invalid inputs, edge cases) - 10 pts
- Handles small/large datasets - 10 pts
- API consistency - 10 pts

### 4.2 Code Quality Assessment (15 min)

Review each implementation:
- Clean, readable code - 10 pts
- Appropriate design - 10 pts
- No over-engineering - 5 pts
- Python conventions - 5 pts

### 4.3 Documentation Assessment (10 min)

Check each implementation:
- Module/class docstrings - 5 pts
- Method documentation - 5 pts
- Usage examples - 5 pts

### 4.4 Testing Assessment (15 min)

Evaluate test suites:
- Test coverage (if tests exist) - 10 pts
- Test quality and organization - 5 pts

**Output**: Quality scores (0-100) for all 4 implementations

---

## Phase 5: Analysis & Reporting (30 minutes)

**Goal**: Compare to predictions and document findings

### 5.1 Compare to Predictions (10 min)

Check each prediction in PREDICTIONS.md:
- ✅ Correct predictions
- ❌ Incorrect predictions (biases detected)
- New surprises

### 5.2 Write Results Comparison (10 min)

Create `RESULTS_COMPARISON.md`:
- Code size: predicted vs actual
- Quality scores: predicted vs actual
- Development time: predicted vs actual
- Bias analysis

### 5.3 Write Experiment Report (10 min)

Create `EXPERIMENT_REPORT.md`:
- Winner identification
- Key findings
- Pattern confirmation (Method 4 consistency)
- Update to CODE_GENERATION_TAXONOMY.md

---

## Success Criteria

### Must Have:
- [x] Predictions documented BEFORE implementation
- [ ] All 4 implementations complete
- [ ] Functional tests run (min 3/4 pass)
- [ ] Quality evaluation complete (100-point scores)
- [ ] Predictions compared to actuals
- [ ] Experiment report written

### Quality Targets:
- [ ] Method 4 scores 90-95/100 (confirms pattern)
- [ ] Method 4 wins overall
- [ ] Development time 1-3 minutes per Task agent
- [ ] Clear winner identified for spawn-solutions use

### Research Goals:
- [ ] Library wrapper pattern validated (N=2 → N=3)
- [ ] Confidence level increased toward ROBUST
- [ ] Bias analysis complete (were corrections effective?)

---

## Deliverables

1. **Implementations** (4):
   - `method-1-prophet/time_series_forecaster.py`
   - `method-2-prophet/time_series_forecaster.py` + tests (if any)
   - `method-3-prophet/time_series_forecaster.py` + tests
   - `method-4-prophet/time_series_forecaster.py` + tests

2. **Documentation**:
   - `EXPERIMENT_REPORT.md` - Comprehensive findings
   - `RESULTS_COMPARISON.md` - Predictions vs actuals
   - `QUALITY_EVALUATION.md` - Detailed scoring
   - Updated `PREDICTIONS.md` - Bias analysis section filled

3. **Tests**:
   - `test_all_implementations.py` - Functional test suite
   - Individual test files from Methods 3-4

4. **Metadata**:
   - `TIMING_DATA.txt` - Development times
   - `SUMMARY.md` - Quick reference

---

## Timeline Summary

| Phase | Duration | Tasks |
|-------|----------|-------|
| 0. Predictions | 30 min | ✅ README, SPEC, PREDICTIONS, PLAN |
| 1. Method 1 | 30 min | Manual baseline implementation |
| 2. Methods 2-4 | 15 min | Parallel Task agent execution |
| 3. Testing | 30 min | Functional tests, metrics collection |
| 4. Evaluation | 60 min | 100-point quality scoring |
| 5. Analysis | 30 min | Predictions comparison, report |
| **Total** | **~2.5 hours** | Complete experiment |

---

**Status**: Planning complete
**Next**: Begin Phase 1 (Method 1 implementation)
**Framework**: V4 with bias corrections from 1.610
