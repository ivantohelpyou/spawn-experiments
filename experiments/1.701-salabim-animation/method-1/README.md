# M/M/1 Queue Animation - Method 1 (Immediate Implementation)

## Overview
This is an animated M/M/1 queue simulation using Python and salabim, created using the "immediate implementation" approach - jumping straight into coding with minimal planning.

## Features
- **Real-time text-based animation** showing queue status and server state
- **Live statistics display** updated every 0.5 simulation time units
- **Visual representation** of customers in queue and server busy/idle status
- **Configurable parameters** (λ=0.8, μ=1.0, duration=60 min by default)
- **Theoretical comparison** with M/M/1 analytical results

## Installation

```bash
# Navigate to method-1 directory
cd experiments/1.701-salabim-animation/method-1/

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install salabim greenlet
```

## Usage

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the animation
python mm1_animation.py
```

## Animation Features

### Display Elements
1. **Header**: Shows simulation title and parameters (λ, μ, ρ)
2. **Progress**: Current simulation time vs total duration
3. **Queue Visualization**:
   - Visual bar showing customers waiting
   - Shows up to 15 customers with █ symbols
   - Displays total count
4. **Server Visualization**:
   - Green "BUSY ●" when processing
   - Red "IDLE ○" when waiting
5. **Live Statistics**:
   - Total arrivals
   - Customers served
   - Current queue length
   - Average wait time
   - Server utilization

### Final Statistics
After simulation completes, displays:
- Observed simulation results
- Queue statistics (mean length, max length, mean wait time)
- Theoretical M/M/1 values for comparison

## Implementation Details

### Components
- **Customer**: Arrives, waits in queue, gets served
- **Server**: Processes customers one at a time
- **CustomerGenerator**: Creates arrivals following Poisson process
- **AnimationDisplay**: Updates screen with live visualization

### Parameters
- λ (lambda_rate): 0.8 customers/min (arrival rate)
- μ (mu): 1.0 customers/min (service rate)
- ρ (rho): 0.8 (80% utilization)
- Duration: 60 minutes

## Code Structure
```
mm1_animation.py  (287 lines)
├── Classes
│   ├── Customer (24 lines)
│   ├── Server (27 lines)
│   ├── CustomerGenerator (13 lines)
│   └── AnimationDisplay (85 lines)
├── Simulation Setup (25 lines)
├── Animation Logic (20 lines)
└── Statistics & Results (45 lines)
```

## Development Approach
**Method 1: Immediate Implementation**
- Started coding immediately with minimal planning
- Built features incrementally
- Adapted to environment constraints (WSL/headless)
- Pivoted from GUI to text-based animation when needed

## Challenges Encountered
1. **GUI limitations in WSL**: tkinter not available
   - **Solution**: Created text-based live animation instead
2. **salabim API details**: Had to learn animation features on-the-fly
   - **Solution**: Used simpler AnimationDisplay component approach
3. **Attribute naming**: `queue.length.max()` vs `queue.length.maximum()`
   - **Solution**: Quick fix after testing

## Total Development Time
Approximately 15-20 minutes of active coding

## Lines of Code
271 lines (excluding blank lines and comments)
