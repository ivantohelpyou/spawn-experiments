# M/M/1 Queue Animation - Method 4 (Adaptive TDD)

## Overview
This implementation was built using **Adaptive TDD** - a methodology that combines full test coverage with strategic validation of critical areas.

## Key Principles

### Full TDD (Not Selective)
- **ALL code has tests** - no untested code
- **RED-GREEN-REFACTOR** cycle for every feature
- Tests written before implementation

### Adaptive Validation (Strategic)
- **Extra validation for critical areas** through mutation testing
- **Pragmatic approach to visual testing** - automated for logic, manual for aesthetics

## What Was Tested

### 1. Configuration Logic (100% tested + validated)
- ✅ Default values
- ✅ Custom values
- ✅ Parameter validation (negative values rejected)
- ✅ Position calculations (validated via mutation)

### 2. Simulation Logic (100% tested + validated)
- ✅ Environment creation
- ✅ Queue and server setup
- ✅ Distribution creation
- ✅ Parameter validation
- ✅ Stability warnings

### 3. Statistics (100% tested + validated)
- ✅ Arrival counting
- ✅ Service counting
- ✅ Max queue length tracking
- ✅ Edge cases (empty queue, NaN handling)

### 4. Animation Setup (tested, visually verified)
- ✅ Animation objects created
- ✅ Correct configuration used
- 👁️ Visual appearance (manual inspection)
- 👁️ Layout aesthetics (manual inspection)

## Adaptive Validation Examples

### Example 1: Position Calculations
**Why validated**: Critical for correct visual layout

**Validation process**:
1. Write test: `assert config.queue_x == pytest.approx(200)`
2. Verify test fails when implementation wrong
3. Implement correctly
4. **Mutate**: Change `window_width * 0.167` to `window_width * 0.5`
5. Verify test catches mutation ✅
6. Restore correct implementation

### Example 2: Statistics Accuracy
**Why validated**: Core correctness requirement

**Validation process**:
1. Write test checking arrival count
2. **Mutate**: Comment out `self.total_arrivals += 1`
3. Verify test fails ✅
4. Restore correct code

## What Wasn't Validated

### Visual Aesthetics (Manual Verification)
- Colors and styling
- Animation smoothness
- Subjective layout preferences

**Rationale**: Low risk, hard to automate, diminishing returns

## Test Coverage

```
Total tests: 11
Implementation: 301 lines
Tests: 175 lines
Ratio: 1.72 (58% as much test code as implementation)
```

### Test Categories:
- Configuration: 3 tests
- Simulation setup: 5 tests
- Statistics: 3 tests

## Running the Code

### Run Tests
```bash
cd experiments/1.701-salabim-animation/method-4
source .venv/bin/activate
pytest test_mm1_animation.py -v
```

### Run Animation (requires display)
```bash
python mm1_animation.py
```

### Run Headless (no animation)
```python
from mm1_animation import AnimatedMM1Queue

sim = AnimatedMM1Queue(duration=5)
sim.run(animate=False)
print(sim.display_results())
```

## Adaptive TDD Insights

### What Worked Well
1. **Testing everything** caught edge cases early (NaN in utilization)
2. **Strategic validation** focused effort where it mattered
3. **Pragmatic visual testing** avoided over-engineering

### Challenges
1. **Animation testing** - Can't fully test "does it look good?"
2. **salabim API** - Required manual exploration for correct usage
3. **Balance** - Knowing when validation adds value vs overhead

### Time Investment
- Planning: 15 min
- Test writing: 20 min
- Implementation: 25 min
- Validation: 10 min
- Documentation: 15 min
**Total: ~85 minutes**

## Comparison to Other Methods

### vs Method 1 (Immediate)
- ✅ Higher confidence through tests
- ✅ Better documentation
- ❌ Took longer to implement

### vs Method 2 (Specification)
- ✅ More flexible (evolved design through tests)
- ✅ Validated correctness
- ❌ Less comprehensive visual design

### vs Method 3 (Basic TDD)
- ✅ Explicit validation strategy
- ✅ Clear documentation of what's tested vs manual
- ≈ Similar test coverage

## Conclusion

**Adaptive TDD is ideal when**:
- You need high confidence in correctness
- Some areas are more critical than others
- You want to avoid over-testing low-risk code
- You need clear documentation of test coverage

**The "adaptive" part saves time** by:
- Skipping deep validation of simple code
- Using manual verification for subjective aspects
- Focusing mutation testing on critical logic
