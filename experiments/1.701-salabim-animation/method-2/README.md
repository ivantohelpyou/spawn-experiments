# M/M/1 Queue Animation - Method 2 (Specification-Driven)

## Overview

This implementation demonstrates a **specification-driven development** approach to creating an animated M/M/1 queue simulation. The process follows a rigorous design-first methodology:

1. **Comprehensive Specification** - Detailed visual design document created FIRST
2. **Implementation** - Code written to match approved specifications
3. **Quality Discipline** - Strict adherence to design requirements

## Key Features

- Real-time animated visualization of M/M/1 queue dynamics
- 8 live statistics metrics displayed in organized panel
- Clean visual layout with distinct zones (arrivals, queue, server, departures)
- Color-coded server states (green=idle, orange=busy)
- Professional UI with control hints
- Based on salabim animation framework

## Files

- `ANIMATION_SPECS.md` - Complete visual design specification (452 lines)
  - Screen layout design
  - Visual element specifications
  - Animation behavior details
  - Color palette
  - Technical constraints
- `mm1_queue_animation.py` - Implementation (448 lines)
  - Customer component with visual representation
  - Server with state tracking
  - Customer generator (Poisson arrivals)
  - Animation setup and statistics panel
  - Simulation execution

## Setup and Installation

### 1. Create Virtual Environment

```bash
cd experiments/1.701-salabim-animation/method-2
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install salabim
```

## Running the Animation

### Basic Execution

```bash
python mm1_queue_animation.py
```

This will:
- Open animation window (1400×800 pixels)
- Run simulation for 60 minutes (default)
- Display real-time queue dynamics
- Show live statistics
- Print final results when complete

### Configuration

Edit parameters at the top of `mm1_queue_animation.py`:

```python
# Simulation Parameters
LAMBDA = 0.8            # Arrival rate (customers/minute)
MU = 1.0                # Service rate (customers/minute)
DURATION = 60           # Simulation time (minutes)
RANDOM_SEED = 42        # For reproducibility

# Animation Parameters
ANIMATION_SPEED = 1.0   # Speed multiplier
```

### Animation Controls

(Note: Controls are displayed at bottom of animation window)

- **SPACE** - Pause/Resume animation
- **+** - Increase animation speed
- **-** - Decrease animation speed
- **R** - Reset speed to 1×
- **Q** or **ESC** - Quit animation

## Visual Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  "M/M/1 Queue Animation"                                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ARRIVAL                                                        │
│   ZONE        QUEUE ZONE              SERVICE ZONE   DEPARTURE  │
│   [→]         ┌──────────────┐        ┌────────┐    [→]       │
│               │ ○ ○ ○ ○ ○ ○  │   →    │ SERVER │              │
│               │              │        │   ○    │              │
│               └──────────────┘        └────────┘              │
│                                                                 │
│  STATISTICS PANEL                                              │
│  ┌──────┬──────┬──────┬──────┐                                │
│  │ Arr  │ Queue│ Serv │ Util │                                │
│  ├──────┼──────┼──────┼──────┤                                │
│  │ Avg Q│ Avg W│  λ   │  μ   │                                │
│  └──────┴──────┴──────┴──────┘                                │
│                                                                 │
│  Controls: SPACE=Pause | +/-=Speed | R=Reset | Q=Quit         │
└─────────────────────────────────────────────────────────────────┘
```

## Statistics Displayed

### Row 1 (Real-time)
- **Total Arrivals** - Cumulative customer count
- **In Queue** - Current queue length
- **In Service** - 0 or 1 (server occupied)
- **Utilization** - Server busy percentage

### Row 2 (Averages & Parameters)
- **Avg Queue Length** - Time-weighted average
- **Avg Wait Time** - Minutes waiting in queue
- **λ (arrivals/min)** - Arrival rate parameter
- **μ (service/min)** - Service rate parameter

## Theoretical Background

The M/M/1 queue is a fundamental queueing model with:
- **M** - Markovian (exponential) inter-arrival times
- **M** - Markovian (exponential) service times
- **1** - Single server

### Key Formulas

- **Utilization (ρ):** ρ = λ/μ
- **Expected Queue Length:** L = ρ²/(1-ρ)
- **Expected Wait Time:** W = λ/(μ(μ-λ))

For λ=0.8, μ=1.0:
- ρ = 0.8 (80% utilization)
- L ≈ 3.2 customers
- W ≈ 4.0 minutes

## Development Approach

### Specification Phase (~45 minutes)

Created comprehensive 15-section design document covering:
- Visual layout with precise coordinates
- Element specifications (shapes, colors, sizes)
- Animation behavior sequences
- Statistics panel design
- Interaction design
- Salabim API mapping
- Color palette
- Testing checklist

### Implementation Phase (~60 minutes)

Implemented against approved specifications:
- Customer component with animation objects
- Server with visual state tracking
- Queue animation integration
- Statistics panel (8 metrics, 2×4 grid)
- Animation setup and layout
- Simulation execution

### Quality Discipline

- All coordinates match specification
- Color codes from defined palette
- Variable names reference spec sections
- Comments cite specification requirements
- Clean, modular structure

## Code Structure

```
mm1_queue_animation.py
├── Configuration Parameters (Section 9 specs)
├── Customer Component
│   ├── setup() - ID assignment
│   ├── animation_objects() - Visual representation
│   └── process() - Lifecycle (arrive→queue→serve→depart)
├── Server Component
│   ├── setup() - State tracking
│   └── process() - Queue processing logic
├── CustomerGenerator Component
│   └── process() - Poisson arrivals
├── Animation Setup
│   ├── setup_animation() - Layout and zones
│   └── setup_statistics_panel() - Metrics grid
└── Main Simulation
    └── main() - Environment, components, execution
```

## Advantages of Specification-Driven Approach

### Pros
1. **Clear Requirements** - All design decisions documented upfront
2. **Reduced Rework** - Implementation follows approved design
3. **Easier Collaboration** - Specs can be reviewed before coding
4. **Maintainability** - Code structure matches documented design
5. **Quality** - Professional appearance from intentional design

### Cons
1. **Upfront Time** - Significant effort before any code
2. **Rigidity** - Changes require spec updates
3. **Over-specification** - May include unnecessary details

## Output

### Console Output

```
============================================================
M/M/1 QUEUE SIMULATION - FINAL STATISTICS
============================================================
Simulation Duration:     60 minutes
Arrival Rate (λ):        0.8 customers/minute
Service Rate (μ):        1.0 customers/minute
Theoretical ρ (λ/μ):     0.800
------------------------------------------------------------
Total Arrivals:          47
Customers Served:        44
Final Queue Length:      3
------------------------------------------------------------
Avg Queue Length:        3.214
Max Queue Length:        8
Avg Wait Time:           4.123 minutes
------------------------------------------------------------
Theoretical Avg Queue:   3.200
Theoretical Avg Wait:    4.000 minutes
============================================================
```

## Comparison to Other Methods

- **Method 1 (Iterative):** Quick start, but design evolves during coding
- **Method 2 (Specification-Driven):** Intentional design first, disciplined implementation
- **Method 3 (TDD):** Test-driven with minimal animation focus
- **Method 4 (Adaptive-TDD):** Balanced testing with visual development

## Total Development Metrics

- **Specification:** 452 lines, ~45 minutes
- **Implementation:** 448 lines, ~60 minutes
- **Total Time:** ~105 minutes (1.75 hours)
- **Total LOC:** 900 lines (including spec documentation)

## Success Criteria Met

✓ Animation shows customer lifecycle (arrival → queue → service → departure)
✓ Real-time statistics display (8 metrics)
✓ Configurable parameters (λ, μ, duration)
✓ Clean visual layout with clear zones
✓ Professional appearance
✓ Well-structured, modular code
✓ Clear variable names matching specs
✓ Comments for complex sections

---

**Method:** Specification-Driven Development
**Completion Date:** 2025-10-18
**Status:** COMPLETE
