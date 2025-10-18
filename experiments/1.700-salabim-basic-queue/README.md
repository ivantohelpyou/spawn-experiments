# Experiment 1.700: Discrete Event Simulation - Basic Queue (M/M/1)

**Status**: 🟡 Ready for Execution
**Domain**: 1.7XX - Simulation & Optimization
**Priority**: P0 CRITICAL - First DES methodology experiment
**Date Created**: 2025-10-18

---

## Experiment Overview

This experiment tests **which development methodology is most effective for discrete event simulation (DES) library integration**, specifically using the salabim library to build a basic M/M/1 queueing system.

This is the **first experiment** in the Simulation & Optimization domain (1.7XX) and provides critical methodology guidance for:
- DES library integration
- Event-driven programming paradigms
- Statistical validation of stochastic outputs
- Simulation correctness verification

---

## Research Questions

1. **Which methodology handles DES library integration best?**
   - Is specification-driven approach helpful for understanding event-driven APIs?
   - Does TDD work well with stochastic, event-driven systems?
   - Can adaptive TDD strategically validate statistical correctness?

2. **How do methodologies handle statistical validation?**
   - Do any naturally compare simulation results to theoretical values?
   - How is reproducibility (random seed) handled?
   - Are parameter constraints (ρ < 1.0) validated?

3. **Does TDD struggle with event-driven programming?**
   - Is there a TDD-DES paradigm mismatch?
   - How do you test stochastic processes?
   - What testing strategies emerge?

---

## Task Summary

Build an M/M/1 queue simulation using salabim that:

- **Arrival Process**: Customers arrive with exponential inter-arrival times (λ = 0.8/min)
- **Service Process**: Single server with exponential service times (μ = 1.0/min)
- **Statistics**: Collect waiting time, queue length, server utilization, etc.
- **Validation**: Compare results to theoretical M/M/1 values
- **Reproducibility**: Support random seed for deterministic runs

**Expected Scope**: 80-150 lines of implementation code

See [TASK_SPECIFICATION.md](./TASK_SPECIFICATION.md) for complete requirements.

---

## Methodology Execution

### Parallel Execution Setup

**IMPORTANT**: All 4 methods should be executed in **parallel** by independent agents/sessions to ensure:
- No cross-contamination between methodologies
- Fair timing comparisons
- Independent problem-solving approaches

### Method Prompts

Each method has a self-contained prompt in its directory:

1. **Method 1**: [method-1/PROMPT.md](./method-1/PROMPT.md) - Immediate Implementation
2. **Method 2**: [method-2/PROMPT.md](./method-2/PROMPT.md) - Specification-Driven
3. **Method 3**: [method-3/PROMPT.md](./method-3/PROMPT.md) - Test-First Development
4. **Method 4**: [method-4/PROMPT.md](./method-4/PROMPT.md) - Adaptive TDD

### Execution Protocol

For each method:
1. Open independent terminal/session
2. Read the method's PROMPT.md file
3. Follow the instructions exactly
4. Do NOT reference other method implementations
5. Commit frequently using atomic commit protocol
6. Complete on dedicated branch (exp-1700-[method-name])

---

## Pre-Experiment Predictions

See [PRE_EXPERIMENT_PREDICTIONS.md](./PRE_EXPERIMENT_PREDICTIONS.md) for detailed predictions.

**Predicted Winner**: Method 4 (Adaptive TDD) - 88-92/100

**Key Uncertainty**: How well does TDD work with event-driven simulation?

**Predicted Rankings**:
1. 🥇 Method 4 (88-92/100) - Strategic validation
2. 🥈 Method 2 (85-90/100) - API understanding
3. 🥉 Method 3 (75-80/100) - TDD-DES potential mismatch
4. Method 1 (70-78/100) - API complexity challenges

---

## Evaluation Criteria

### Code Quality Metrics

**Code Structure** (20 points):
- Clear organization
- Separation of concerns (arrival, service, stats)
- Customer/component class design
- Configuration management

**Error Handling** (20 points):
- Parameter validation (λ, μ > 0)
- Stability check (ρ = λ/μ < 1.0)
- Input validation
- Error messages

**Testing** (20 points):
- Test coverage
- Reproducibility tests (random seed)
- Parameter validation tests
- Statistical validation tests

**Documentation** (20 points):
- Code comments
- Usage instructions
- Parameter documentation
- Output interpretation

**Maintainability** (20 points):
- Readability
- Modularity
- Easy to modify parameters
- Easy to extend

**Performance** (20 points):
- Development time
- Code efficiency
- Lines of code

### Simulation-Specific Criteria

**Statistical Validation**:
- Are results compared to theoretical M/M/1 values?
- Is variance/randomness acknowledged?
- Are results within reasonable bounds?

**Reproducibility**:
- Does fixed random seed produce identical results?
- Is seed configurable?
- Are results documented?

**API Usage**:
- Correct use of salabim Components
- Proper Environment setup
- Appropriate statistics collection

---

## Expected Outcomes

### What We'll Learn

1. **Methodology-DES Fit**: Quantitative data on which approach works best for discrete event simulation

2. **Library Learning Patterns**: Does specification phase help with novel paradigms (event-driven)?

3. **Testing Strategies**: How do different methodologies test stochastic, event-driven code?

4. **Statistical Validation**: Which approaches naturally validate correctness against theory?

5. **TDD Boundaries**: Does TDD struggle with certain problem types (event-driven, stochastic)?

### Applications

Findings will inform:
- Future simulation experiments (1.701-1.703)
- spawn-solutions simulation project methodology selection
- Library integration best practices for event-driven APIs
- Testing strategy recommendations for DES code

---

## Post-Execution Tasks

After all 4 methods complete:

1. **Timing Data**: Record development time for each method
2. **Code Quality Evaluation**: Score all implementations using rubric
3. **Functional Testing**: Verify all produce correct statistical outputs
4. **Comparative Analysis**: Generate EXPERIMENT_REPORT.md
5. **Prediction Analysis**: Compare actual vs predicted outcomes
6. **Pattern Extraction**: Document methodology-specific findings

---

## Directory Structure

```
experiments/1.700-salabim-basic-queue/
├── README.md (this file)
├── TASK_SPECIFICATION.md (complete requirements)
├── PRE_EXPERIMENT_PREDICTIONS.md (AI predictions before execution)
├── method-1/
│   ├── PROMPT.md (self-contained execution instructions)
│   └── [implementation files]
├── method-2/
│   ├── PROMPT.md
│   └── [implementation files]
├── method-3/
│   ├── PROMPT.md
│   └── [implementation files]
└── method-4/
    ├── PROMPT.md
    └── [implementation files]
```

After execution:
```
├── EXPERIMENT_REPORT.md (results and analysis)
├── QUALITY_EVALUATION.md (detailed scoring)
├── RESULTS_COMPARISON.md (cross-method comparison)
└── methodology_comparison_demo.py (automated testing script)
```

---

## Related Experiments

**Library Integration Series**:
- 1.610 - Library Wrapper: Text Processing (Method 4 winner, 92-94/100)
- 1.611 - Library Wrapper: Time Series (planned)
- 1.612 - Library Wrapper: ML/Gradient Boosting (planned)

**Simulation & Optimization Series**:
- **1.700 - M/M/1 Queue** (this experiment) ← Foundation
- 1.701 - Simulation Animation (planned)
- 1.702 - Grid Search + Simulation (planned)
- 1.703 - scipy.optimize + Simulation (planned)

---

## Research Context

**Domain Coverage Before 1.700**:
- ✅ Input Validation: 5 experiments (ROBUST)
- ✅ Simple Algorithms: 4 experiments (ADEQUATE)
- ✅ Creative LLM: 3 experiments (PROVISIONAL)
- ⚠️ Library Wrappers: 2 experiments (PROVISIONAL)
- ⚠️ Analytical LLM: 1 experiment (INSUFFICIENT)
- ❌ **Simulation & Optimization: 0 experiments (NO DATA)** ← We are here

**After 1.700**:
- ✅ Simulation & Optimization: 1 experiment (INITIAL DATA)

---

## Status Tracking

- [x] Task specification created
- [x] Pre-experiment predictions recorded
- [x] Method prompts generated
- [ ] Method 1 execution
- [ ] Method 2 execution
- [ ] Method 3 execution
- [ ] Method 4 execution
- [ ] Quality evaluation
- [ ] Experiment report
- [ ] Pattern documentation

---

**Created**: 2025-10-18
**Status**: Ready for parallel execution
**Next Step**: Execute all 4 methods simultaneously using their respective PROMPT.md files
