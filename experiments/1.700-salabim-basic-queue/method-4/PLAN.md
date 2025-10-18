# Method 4: Adaptive TDD - M/M/1 Queue Simulation

## Requirements Analysis
- M/M/1 queue: Markovian arrivals, Markovian service, 1 server
- Exponential inter-arrival times (λ=0.8 customers/min)
- Exponential service times (μ=1.0 customers/min)
- Statistics: arrivals, served, avg wait, avg queue length, utilization, max queue
- Configurable duration (default: 480 min)
- Random seed for reproducibility (default: 42)
- Parameter validation (ρ = λ/μ < 1.0 for stability)

## TDD Components to Build
1. Parameter validation (with stability check) - VALIDATE
2. Customer arrival process - Standard TDD
3. Service process - Standard TDD
4. Statistics collection - VALIDATE (statistical correctness)
5. Reproducibility with random seed - VALIDATE
6. Results display - Standard TDD
7. Main simulation orchestration - Standard TDD

## Areas for Adaptive Validation
1. **Parameter validation** - Test stability warning (ρ >= 1.0)
2. **Statistical outputs** - Verify against M/M/1 theory
3. **Reproducibility** - Same seed → same results
4. **Queue dynamics** - Proper FIFO behavior

## Validation Strategy
For complex areas, use mutation testing:
- Write failing test (RED)
- Write buggy implementation
- Verify test fails (if passes, fix test)
- Write correct implementation (GREEN)

## Expected Development Flow
1. Test parameter validation → validate warning logic
2. Test customer generation → standard TDD
3. Test service process → standard TDD
4. Test statistics → validate against theory
5. Test reproducibility → validate determinism
6. Test display → standard TDD
7. Integration test → validate full simulation
