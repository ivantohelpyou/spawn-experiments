# Experiment 1.701: Discrete Event Simulation - Animation

## Experiment Overview

**Experiment Number**: 1.701
**Domain**: 1.7XX - Simulation & Optimization
**Library**: salabim (Discrete Event Simulation with built-in animation)
**Applications**: Teaching discrete event simulation, visual demonstrations, stakeholder presentations, debugging simulation logic

## Task Description

Add **real-time animation** to the M/M/1 queue simulation from Experiment 1.700 using salabim's built-in animation features.

**Animation Requirements**:
- Visualize customers arriving at the queue
- Show customers waiting in line (FIFO order)
- Animate customers moving to server when their turn comes
- Show server busy/idle states visually
- Display live statistics (arrivals, queue length, utilization)
- Smooth, clear animation that runs in real-time or accelerated time

## Core Requirements

### 1. Simulation Parameters (Same as 1.700)
- **Arrival Rate (λ)**: Configurable (default: 0.8 customers/minute)
- **Service Rate (μ)**: Configurable (default: 1.0 customers/minute)
- **Simulation Duration**: Configurable (default: 60 minutes for visualization)
- **Random Seed**: Configurable for reproducibility (default: 42)
- **Animation Speed**: Configurable time acceleration (default: real-time or 10x)

### 2. Visual Elements

#### Customer Visualization
- **Appearance**: Simple shapes (circles, squares, or icons)
- **Arrival**: Animate customer appearing at entrance
- **Queue Position**: Show customer position in line
- **Movement**: Animate transition from queue to server
- **Color Coding**: Optional (e.g., different colors for waiting time)

#### Queue Visualization
- **Queue Area**: Clearly defined waiting area
- **FIFO Display**: Visual confirmation of first-in-first-out order
- **Dynamic Length**: Queue grows/shrinks as customers arrive/depart
- **Position**: Customers arranged in line (horizontal or vertical)

#### Server Visualization
- **Server Area**: Clearly defined service area
- **Busy/Idle State**: Visual indicator (color, label, or animation)
- **Customer Being Served**: Show which customer is currently at server
- **Service Progress**: Optional progress indicator

#### Statistics Display
- **Live Counters**: Update in real-time during simulation
  - Total arrivals
  - Total served
  - Current queue length
  - Server utilization (running average)
- **Time Display**: Current simulation time
- **Parameters**: λ, μ, ρ displayed on screen

### 3. Animation Control

**Basic Controls**:
- Start/pause simulation (optional, depending on salabim capabilities)
- Speed control (slow motion to fast forward)
- Clean exit when simulation completes

**Display**:
- Window size: Reasonable default (e.g., 800x600)
- Clear layout with labels
- Readable text for statistics

### 4. Code Organization

Must maintain clean separation:
- Simulation logic (from 1.700)
- Animation/visualization code
- Configuration/parameters
- Statistics collection

### 5. Output

**During Animation**:
- Live visual display of queue simulation
- Real-time statistics updates
- Clear indication of simulation state

**After Animation**:
- Final statistics summary (same as 1.700)
- Option to run with/without animation (command-line flag)

## Technical Constraints

### Required Library
- **salabim**: Discrete event simulation with animation
  - Install: `pip install salabim`
  - Animation features: `AnimateQueue`, `AnimateText`, `Animate` objects
  - Documentation: https://www.salabim.org/manual/Animation.html

### Programming Language
- **Python 3.8+**

### Animation Platform
- Uses salabim's built-in animation (likely tkinter-based)
- Should work cross-platform (Windows, Mac, Linux)

## Success Criteria

1. **Functional Animation**: Simulation runs with smooth visual display
2. **Visual Clarity**: Easy to understand what's happening
3. **Accurate Representation**: Animation matches simulation logic
4. **Performance**: Runs smoothly without lag (at least 10x speed)
5. **Configurable**: Can run with/without animation via command-line
6. **Reproducible**: Same seed produces same behavior

## Animation-Specific Validation

**Visual Correctness**:
- Queue length on screen matches statistics counter
- Customers are served in FIFO order visually
- Server shows busy when customer present, idle otherwise
- Total arrivals counter increments with each new customer

**Performance**:
- No visual lag or stuttering
- Runs smoothly at 10x or faster acceleration
- Statistics update correctly in real-time

## Explicit Exclusions

**Do NOT implement**:
- Advanced graphics (stick with simple shapes)
- Interactive controls (clicking on customers, dragging, etc.)
- Multiple queues or servers (single M/M/1 only)
- Historical charts/graphs (just live stats)
- Sound effects
- 3D visualization
- Video recording/export features
- Optimization loops (that's 1.702-1.703)

## Expected Scope

- **Estimated LOC**: 150-250 lines (100-150 for animation on top of 1.700 base)
- **Core Components**: AnimateQueue, AnimateText for stats, customer visualization
- **External Dependencies**: salabim only

## Research Questions

This experiment answers:
1. Which methodology handles visualization code best?
2. Does TDD work for visual/graphical code?
3. How do methodologies test visual correctness?
4. Does specification-driven help with animation layout?
5. Is there a trade-off between development speed and visual quality?

## Relationship to 1.700

**Builds on**: Experiment 1.700 - Basic M/M/1 Queue
- Same simulation logic
- Same parameters and statistics
- **Adds**: Visual animation layer

**Option**: Can extend 1.700 code or start fresh
- Extending: Add animation to existing implementation
- Fresh: Copy concepts, rewrite with animation in mind

## Use Cases

**General Applications** (generic, reusable):
- Teaching discrete event simulation concepts
- Stakeholder demonstrations (visual > statistical tables)
- Debugging simulation logic (watch behavior unfold)
- Understanding queue dynamics visually
- Presentation materials for any queuing system
- Validating FIFO discipline visually
- Demonstrating queue theory concepts (Little's Law, utilization, etc.)

**Applicable Domains**:
- Customer service centers (help desk queues)
- Manufacturing (work-in-progress queues)
- Healthcare (patient waiting rooms)
- Network traffic (packet queues)
- Retail (checkout line visualization)
- Call centers (caller waiting visualization)
- Any single-server queuing system

## Theoretical Validation

Animation should match theoretical M/M/1 behavior:
- With ρ = 0.8, queue should hover around 3-4 customers (visual confirmation)
- Server should be busy ~80% of the time (visual observation)
- Queue should grow during busy periods, shrink during idle periods

## Development Recommendations

**Start Simple**:
1. Get basic animation working (customers appearing)
2. Add queue visualization
3. Add server visualization
4. Add statistics overlay
5. Polish and refine

**salabim Animation Tips**:
- Use `AnimateQueue` for automatic queue visualization
- Use `AnimateText` for live statistics
- Use `Animate` for custom shapes
- Set `env.animate(True)` to enable animation
- Use `env.speed()` to control animation speed

## Success Metrics

**Baseline**: Must equal or exceed 1.700 simulation quality
**Animation**: Must clearly show queue dynamics
**Performance**: Must run at 10x speed minimum
**Code Quality**: Should maintain clean architecture from 1.700
**Development Time**: Compare to 1.700 times (will be longer due to visualization)
