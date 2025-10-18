# M/M/1 Queue Simulation - Implementation Specifications

**Experiment ID:** 1.700
**Method:** 2 (Specification-Driven)
**Library:** salabim (Python discrete event simulation)
**Version:** 1.0
**Date:** 2025-10-18

---

## 1. EXECUTIVE SUMMARY

This document specifies the complete implementation of an M/M/1 queue simulation using the salabim discrete event simulation library. The simulation models a single-server queueing system with exponential inter-arrival and service times, collecting comprehensive statistics for performance analysis.

**Key Features:**
- Exponential arrival process (Poisson arrivals)
- Single server with exponential service times
- Configurable simulation parameters
- Comprehensive statistics collection
- Parameter validation and stability warnings
- Reproducible results via random seeding

---

## 2. SYSTEM ARCHITECTURE

### 2.1 Component Overview

```
┌─────────────────────────────────────────────────────────┐
│                  Simulation Controller                   │
│  - Parameter validation                                  │
│  - Environment initialization                            │
│  - Statistics coordination                               │
└─────────────────────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
   ┌────▼────┐    ┌──────▼──────┐   ┌────▼─────┐
   │ Customer│    │   Server    │   │Statistics│
   │Generator│    │  Component  │   │ Collector│
   └─────────┘    └─────────────┘   └──────────┘
        │                │                │
        │                │                │
        └────────────────┴────────────────┘
                         │
                    ┌────▼────┐
                    │  Queue  │
                    │(salabim)│
                    └─────────┘
```

### 2.2 salabim Components

1. **Environment**: `sim.Environment()` - Core simulation engine
2. **Customer Component**: `sim.Component` subclass for arriving customers
3. **Server Component**: `sim.Component` subclass for service process
4. **Queue**: `sim.Queue()` - FIFO queue for waiting customers
5. **Monitor**: `sim.Monitor()` - Time-weighted statistics collection

---

## 3. API DESIGN

### 3.1 Main Function Signature

```python
def run_mm1_simulation(
    arrival_rate: float = 0.8,      # λ: customers per minute
    service_rate: float = 1.0,      # μ: customers per minute
    sim_duration: float = 480.0,    # minutes (8 hours default)
    random_seed: int = 42,          # reproducibility
    verbose: bool = True            # output control
) -> dict:
    """
    Run M/M/1 queue simulation.

    Returns:
        dict with keys:
            - customers_arrived: int
            - customers_served: int
            - avg_waiting_time: float (minutes)
            - avg_queue_length: float
            - max_queue_length: int
            - server_utilization: float (0-1)
            - simulation_time: float (minutes)
            - traffic_intensity: float (ρ)
    """
```

### 3.2 Component Classes

#### 3.2.1 CustomerGenerator

```python
class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times."""

    def __init__(self, arrival_rate, server_queue, **kwargs):
        """
        Args:
            arrival_rate: λ (customers per minute)
            server_queue: sim.Queue for waiting customers
        """

    def process(self):
        """
        Main process:
        1. Wait exponential(1/λ) time
        2. Create Customer component
        3. Add to server_queue
        4. Increment arrival counter
        5. Repeat
        """
```

#### 3.2.2 Customer

```python
class Customer(sim.Component):
    """Individual customer entity."""

    def __init__(self, arrival_time, customer_id, **kwargs):
        """
        Args:
            arrival_time: Time customer enters system
            customer_id: Unique identifier
        """

    def process(self):
        """
        Customer process:
        1. Enter server queue
        2. Wait for service
        3. Record waiting time
        4. Exit system
        """
```

#### 3.2.3 Server

```python
class Server(sim.Component):
    """Server process with exponential service times."""

    def __init__(self, service_rate, server_queue, **kwargs):
        """
        Args:
            service_rate: μ (customers per minute)
            server_queue: sim.Queue to serve from
        """

    def process(self):
        """
        Server process:
        1. Wait for customer in queue
        2. Serve for exponential(1/μ) time
        3. Record service completion
        4. Update utilization statistics
        5. Repeat
        """
```

---

## 4. STATISTICS COLLECTION STRATEGY

### 4.1 Metrics to Collect

| Metric | Type | Collection Method | salabim Tool |
|--------|------|-------------------|--------------|
| Total Customers Arrived | Counter | Increment on arrival | Python int |
| Total Customers Served | Counter | Increment on completion | Python int |
| Waiting Times | Time-series | Per customer | List accumulation |
| Queue Length | Time-weighted | Continuous | `sim.Queue.length` |
| Max Queue Length | Peak value | Track maximum | `sim.Queue.length_of_stay.maximum()` |
| Server Utilization | Time-weighted | Busy/total time | Monitor busy state |

### 4.2 Statistics Implementation

```python
class SimulationStats:
    """Centralized statistics collection."""

    def __init__(self):
        self.customers_arrived = 0
        self.customers_served = 0
        self.waiting_times = []  # List of individual waiting times
        self.server_busy_time = 0.0
        self.last_busy_start = None

    def record_arrival(self):
        self.customers_arrived += 1

    def record_service_start(self, current_time):
        if self.last_busy_start is None:
            self.last_busy_start = current_time

    def record_service_end(self, current_time, waiting_time):
        self.customers_served += 1
        self.waiting_times.append(waiting_time)
        if self.last_busy_start is not None:
            # Service time already elapsed, just mark server free
            self.last_busy_start = None

    def record_busy_period(self, start_time, end_time):
        self.server_busy_time += (end_time - start_time)

    def compute_final_stats(self, sim_time, queue):
        """Compute derived statistics at simulation end."""
        return {
            'customers_arrived': self.customers_arrived,
            'customers_served': self.customers_served,
            'avg_waiting_time': (
                sum(self.waiting_times) / len(self.waiting_times)
                if self.waiting_times else 0.0
            ),
            'avg_queue_length': queue.length.mean(),
            'max_queue_length': int(queue.length.maximum()),
            'server_utilization': self.server_busy_time / sim_time,
            'simulation_time': sim_time
        }
```

### 4.3 Queue Length Monitoring

salabim automatically tracks queue length over time using its internal Monitor:
- `queue.length.mean()` - time-weighted average
- `queue.length.maximum()` - peak value
- `queue.length.minimum()` - minimum value

---

## 5. PARAMETER VALIDATION

### 5.1 Validation Rules

```python
def validate_parameters(arrival_rate, service_rate, sim_duration, random_seed):
    """
    Validate simulation parameters.

    Checks:
    1. arrival_rate > 0
    2. service_rate > 0
    3. sim_duration > 0
    4. random_seed >= 0
    5. Stability: ρ = λ/μ < 1.0 (warn if >= 1.0)

    Raises:
        ValueError: If parameters invalid

    Warns:
        If traffic intensity >= 1.0 (unstable system)
    """
    if arrival_rate <= 0:
        raise ValueError(f"arrival_rate must be > 0, got {arrival_rate}")

    if service_rate <= 0:
        raise ValueError(f"service_rate must be > 0, got {service_rate}")

    if sim_duration <= 0:
        raise ValueError(f"sim_duration must be > 0, got {sim_duration}")

    if random_seed < 0:
        raise ValueError(f"random_seed must be >= 0, got {random_seed}")

    rho = arrival_rate / service_rate
    if rho >= 1.0:
        import warnings
        warnings.warn(
            f"Traffic intensity ρ = {rho:.3f} >= 1.0. "
            f"System is unstable - queue will grow unbounded!",
            UserWarning
        )

    return rho
```

---

## 6. OUTPUT FORMAT

### 6.1 Console Output Design

```
================================================================================
                        M/M/1 QUEUE SIMULATION RESULTS
================================================================================

SIMULATION PARAMETERS
  Arrival Rate (λ):           0.800 customers/min
  Service Rate (μ):           1.000 customers/min
  Traffic Intensity (ρ):      0.800
  Simulation Duration:        480.00 minutes
  Random Seed:                42
  System Status:              STABLE (ρ < 1.0)

PERFORMANCE METRICS
  Total Customers Arrived:    385
  Total Customers Served:     383
  Customers in System:        2

QUEUE STATISTICS
  Average Waiting Time:       3.45 minutes
  Average Queue Length:       2.87 customers
  Maximum Queue Length:       12 customers

SERVER STATISTICS
  Server Utilization:         79.8%
  Idle Time:                  20.2%
  Average Service Time:       1.00 minutes (theoretical: 1.00)

THEORETICAL COMPARISON (M/M/1 Formulas)
  Expected Queue Length (L):  4.00 customers
  Expected Wait Time (W):     5.00 minutes
  Expected Utilization (ρ):   80.0%

================================================================================
Simulation completed successfully.
================================================================================
```

### 6.2 Structured Return Value

```python
{
    'customers_arrived': 385,
    'customers_served': 383,
    'avg_waiting_time': 3.45,
    'avg_queue_length': 2.87,
    'max_queue_length': 12,
    'server_utilization': 0.798,
    'simulation_time': 480.0,
    'traffic_intensity': 0.8,
    'theoretical_L': 4.0,
    'theoretical_W': 5.0
}
```

---

## 7. IMPLEMENTATION PHASES

### Phase 1: Core Structure (Estimated: 30 min)
- [ ] Set up salabim environment
- [ ] Implement parameter validation
- [ ] Create basic component scaffolding
- [ ] Test environment initialization

### Phase 2: Customer Generation (Estimated: 20 min)
- [ ] Implement CustomerGenerator component
- [ ] Implement Customer component
- [ ] Test arrival process
- [ ] Verify exponential inter-arrival times

### Phase 3: Server Process (Estimated: 20 min)
- [ ] Implement Server component
- [ ] Connect to queue
- [ ] Test service process
- [ ] Verify exponential service times

### Phase 4: Statistics Collection (Estimated: 30 min)
- [ ] Implement SimulationStats class
- [ ] Integrate with components
- [ ] Calculate time-weighted averages
- [ ] Test all metrics

### Phase 5: Output Formatting (Estimated: 15 min)
- [ ] Implement console output formatter
- [ ] Add theoretical calculations
- [ ] Format tables and alignment
- [ ] Test edge cases

### Phase 6: Integration & Testing (Estimated: 15 min)
- [ ] End-to-end simulation test
- [ ] Validate against theoretical values
- [ ] Test edge cases (high ρ, low ρ)
- [ ] Documentation

**Total Estimated Implementation Time:** 130 minutes (2.2 hours)

---

## 8. ERROR HANDLING

### 8.1 Exception Strategy

```python
try:
    results = run_mm1_simulation(...)
except ValueError as e:
    print(f"Parameter Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Simulation Error: {e}")
    sys.exit(1)
```

### 8.2 Edge Cases

1. **Zero arrivals**: Handle empty statistics gracefully
2. **Unstable system (ρ >= 1.0)**: Warn but allow (for educational purposes)
3. **Very short simulation**: May have high variance
4. **Division by zero**: Check before computing averages

---

## 9. TESTING STRATEGY

### 9.1 Unit Tests (Optional for this experiment)

- Test parameter validation
- Test individual components in isolation
- Test statistics calculations

### 9.2 Integration Tests

1. **Sanity Test**: Run with ρ = 0.8, verify metrics in reasonable range
2. **Light Load Test**: ρ = 0.3, expect low waiting times
3. **Heavy Load Test**: ρ = 0.95, expect high waiting times
4. **Reproducibility Test**: Same seed produces same results

### 9.3 Theoretical Validation

Compare simulation results against M/M/1 formulas:
- L = ρ / (1 - ρ) (average number in system)
- W = 1 / (μ - λ) (average time in system)
- Utilization = ρ

Expected: Simulation within 10-20% of theoretical (due to finite run)

---

## 10. FILE STRUCTURE

```
method-2/
├── SPECIFICATIONS.md          # This document
├── mm1_simulation.py          # Main implementation
├── requirements.txt           # salabim dependency
├── .venv/                     # Virtual environment
├── README.md                  # Usage instructions
└── output_example.txt         # Sample output
```

---

## 11. DEPENDENCIES

```
# requirements.txt
salabim>=23.0.0
```

**Standard Library Usage:**
- `random` (via salabim for distributions)
- `warnings` (for stability warnings)
- `sys` (for exit codes)
- `typing` (for type hints)

---

## 12. THEORETICAL BACKGROUND

### M/M/1 Queue Formulas (Kendall Notation)

- **M/M/1**: Markovian arrivals / Markovian service / 1 server
- **Traffic Intensity**: ρ = λ / μ
- **Stability Condition**: ρ < 1
- **Average # in System**: L = ρ / (1 - ρ)
- **Average Time in System**: W = 1 / (μ - λ)
- **Average # in Queue**: Lq = ρ² / (1 - ρ)
- **Average Time in Queue**: Wq = ρ / (μ - λ)

### salabim Distribution Mapping

- **Exponential inter-arrival**: Use `sim.Exponential(mean=1/λ)`
- **Exponential service**: Use `sim.Exponential(mean=1/μ)`

---

## 13. ACCEPTANCE CRITERIA

### Functional Requirements
✓ Uses salabim discrete event simulation library
✓ Simulates exponential arrivals with λ=0.8
✓ Single server with exponential service μ=1.0
✓ Collects all required statistics
✓ Runs for configurable duration (default 480 min)
✓ Uses random seed for reproducibility
✓ Displays results in clear format
✓ Validates parameters and warns if unstable

### Quality Requirements
✓ Code is readable and well-documented
✓ Output is professional and informative
✓ Results are within expected theoretical range
✓ No external web dependencies

---

## 14. REVISION HISTORY

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-10-18 | Claude | Initial specification |

---

**END OF SPECIFICATIONS**

**Approval Status:** ✓ APPROVED FOR IMPLEMENTATION
**Estimated Implementation Time:** 2.2 hours
**Implementation Start:** Upon specification approval
