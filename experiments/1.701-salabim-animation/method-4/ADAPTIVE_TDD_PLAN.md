# Adaptive TDD Plan for M/M/1 Queue Animation

## Objective
Build an animated M/M/1 queue simulation with FULL TDD coverage and ADAPTIVE validation.

## Key Principles
- **Test EVERYTHING**: All code gets tests (not selective)
- **Adaptive Validation**: Extra verification for critical/complex areas
- **Pragmatic Visual Testing**: Automated tests for logic, manual for aesthetics

## Components to Build

### 1. Animation Configuration (TEST + VALIDATE)
- Window setup parameters
- Animation speed control
- Color schemes
- Position calculations
**Why validate**: Critical for correct visual layout

### 2. Visual Elements (TEST + VALIDATE)
- Queue area representation
- Server area representation
- Customer visualization
- Positioning logic
**Why validate**: Animation won't work if elements are positioned incorrectly

### 3. Simulation Integration (TEST + VALIDATE)
- Customer arrivals sync with animation
- Queue state reflects simulation
- Server state reflects simulation
**Why validate**: Core correctness - animation must match simulation

### 4. Statistics Display (TEST + VALIDATE)
- Live counter updates
- Average calculations
- Utilization display
**Why validate**: Statistical accuracy is critical

### 5. Visual Polish (MANUAL INSPECTION)
- Colors and aesthetics
- Smooth animations
- Layout appearance
**Why not validate**: Subjective, hard to test, lower risk

## Test Strategy

### What to Test (100% of code)
1. Configuration validation (parameters in range)
2. Animation object creation (all elements present)
3. Position calculations (correct coordinates)
4. Statistics updates (correct values)
5. Customer lifecycle (arrive, queue, serve, leave)
6. Error handling (invalid inputs)

### What to Validate (adaptive - critical areas)
1. Animation setup - mutate to verify test catches missing elements
2. Position calculations - mutate to verify test catches wrong coords
3. Queue/server state sync - mutate to verify test catches desyncs
4. Statistics accuracy - mutate to verify test catches wrong calcs

### What NOT to Validate
1. Visual aesthetics (manual check)
2. Animation smoothness (manual check)
3. Color choices (manual check)

## Validation Approach

### Quick Mutation Testing
For each critical area:
1. Write test
2. Verify it fails when expected
3. Implement correctly
4. Manually mutate implementation
5. Verify test catches mutation
6. Restore correct implementation

### Example:
```python
# Test: verify queue position calculation
def test_queue_position():
    config = AnimationConfig(window_width=800)
    assert config.queue_x == 200  # Left side

# Validation: Mutate config.queue_x to 999
# Run test - should fail
# Restore correct value
```

## Development Flow

1. **RED**: Write failing test
2. **VALIDATE** (if critical): Check test robustness
3. **GREEN**: Implement correctly
4. **REFACTOR**: Clean up
5. **COMMIT**: Document progress

## Success Criteria

- All code has tests
- Critical tests validated
- Visual elements work (manual check)
- Animation matches simulation state
- Statistics are accurate
- Documentation explains what's tested vs manual

## Time Tracking
Start: [Record when starting]
End: [Record when complete]
