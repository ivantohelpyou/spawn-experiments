# Experiment 1.700: Discrete Event Simulation - Basic Queue (M/M/1)

## Experiment Overview

**Experiment Number**: 1.700
**Domain**: 1.7XX - Simulation & Optimization
**Library**: salabim (Discrete Event Simulation)
**Applications**: Customer service queues, call centers, manufacturing, network traffic analysis

## Task Description

Build a basic M/M/1 queue simulation using the salabim discrete event simulation library.

**M/M/1 Queue Definition**:
- Single server queue system
- Markovian (exponential) arrival process
- Markovian (exponential) service process
- First-Come-First-Served (FCFS) discipline
- Infinite queue capacity

## Core Requirements

### 1. Simulation Parameters
- **Arrival Rate (λ)**: Configurable, customers per time unit (default: 0.8 customers/minute)
- **Service Rate (μ)**: Configurable, customers per time unit (default: 1.0 customers/minute)
- **Simulation Duration**: Configurable time units (default: 480 minutes / 8 hours)
- **Random Seed**: Configurable for reproducibility (default: 42)

### 2. Customer Generation
- Customers arrive according to exponential inter-arrival time distribution
- Each customer has a unique ID
- Customer arrival time recorded

### 3. Service Process
- Single server processes one customer at a time
- Service time follows exponential distribution
- Server idle when no customers in queue

### 4. Queue Management
- FIFO (First-In-First-Out) queue discipline
- Track queue length over time
- Track waiting time for each customer

### 5. Statistics Collection

Must collect and report the following metrics:
- **Total customers arrived**: Count of all customers entering system
- **Total customers served**: Count of all customers who completed service
- **Average waiting time**: Mean time customers spend waiting in queue (excluding service time)
- **Average queue length**: Mean number of customers in queue over simulation duration
- **Server utilization**: Percentage of time server is busy
- **Maximum queue length**: Peak number of customers waiting
- **Average time in system**: Mean total time (waiting + service) per customer

### 6. Output Format

Display results in clear, readable format:
```
=== M/M/1 Queue Simulation Results ===
Simulation Duration: 480.00 minutes
Arrival Rate (λ): 0.80 customers/minute
Service Rate (μ): 1.00 customers/minute
Theoretical Utilization (ρ): 0.80

--- Performance Metrics ---
Total Customers Arrived: [count]
Total Customers Served: [count]
Average Waiting Time: [time] minutes
Average Time in System: [time] minutes
Average Queue Length: [count] customers
Maximum Queue Length: [count] customers
Server Utilization: [percentage]%
```

### 7. Validation

Implementation must include:
- Parameter validation (λ < μ for stable queue)
- Warning if utilization ρ = λ/μ >= 1.0 (unstable system)
- Reproducibility with fixed random seed

## Technical Constraints

### Required Library
- **salabim**: Discrete event simulation framework
  - Install: `pip install salabim`
  - Documentation: https://www.salabim.org/

### Programming Language
- **Python 3.8+**

### Code Organization
- Single executable Python file with main simulation
- Clear separation of concerns (customer class, simulation setup, statistics)
- Configurable parameters via function arguments or command-line

## Success Criteria

1. **Functional**: Simulation runs to completion and produces all required statistics
2. **Accurate**: Results match theoretical expectations (within statistical variation)
3. **Reproducible**: Same random seed produces identical results
4. **Configurable**: Easy to modify arrival rate, service rate, duration
5. **Clear Output**: Results presented in human-readable format

## Theoretical Validation

For stable M/M/1 queue (ρ = λ/μ < 1), theoretical values:
- **Average customers in system (L)**: ρ / (1 - ρ)
- **Average customers in queue (Lq)**: ρ² / (1 - ρ)
- **Average time in system (W)**: 1 / (μ - λ)
- **Average waiting time (Wq)**: ρ / (μ - λ)
- **Server utilization**: ρ = λ/μ

With default parameters (λ=0.8, μ=1.0):
- ρ = 0.8
- Expected Lq ≈ 3.2 customers
- Expected Wq ≈ 4.0 minutes
- Expected W ≈ 5.0 minutes

*Note: Simulation results will vary due to randomness but should be close to theoretical values with sufficient simulation duration.*

## Explicit Exclusions

**Do NOT implement**:
- Multiple servers (M/M/c)
- Non-exponential distributions
- Priority queues
- Balking or reneging customers
- Graphical animation (covered in Experiment 1.701)
- Optimization loops (covered in Experiments 1.702-1.703)
- Database persistence
- Web interface

## Expected Scope

- **Estimated LOC**: 80-150 lines
- **Core Components**: Customer class, arrival process, service process, statistics collector
- **External Dependencies**: salabim only

## Research Questions

This experiment answers:
1. Which methodology is most effective for DES library integration?
2. Does specification-driven approach help with understanding salabim API?
3. Do TDD approaches struggle with event-driven simulation paradigm?
4. Is adaptive TDD able to strategically validate simulation correctness?
5. How do methodologies handle statistical validation of simulation outputs?
