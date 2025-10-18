# METHOD 1: Immediate Implementation - M/M/1 Queue Simulation

## Overview
This is an M/M/1 queue simulation implemented using the salabim discrete event simulation library. The implementation was created using METHOD 1 (Immediate Implementation) - starting to code immediately with minimal planning.

## What is an M/M/1 Queue?
- **First M**: Markovian (exponential) arrival process
- **Second M**: Markovian (exponential) service process
- **1**: Single server

## Features
- Exponential inter-arrival times (configurable arrival rate λ)
- Single server with exponential service times (configurable service rate μ)
- Comprehensive statistics collection:
  - Total customers arrived
  - Total customers served
  - Average waiting time
  - Average queue length
  - Maximum queue length observed
  - Server utilization
- Configurable simulation duration
- Reproducible results via random seed
- Parameter validation (warns if system is unstable: ρ >= 1.0)
- Command-line argument support

## Installation

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install salabim greenlet
```

## Usage

### Basic Usage (Default Parameters)
```bash
python mm1_queue.py
```

Default parameters:
- Arrival rate (λ): 0.8 customers/min
- Service rate (μ): 1.0 customers/min
- Duration: 480 minutes (8 hours)
- Random seed: 42

### Custom Parameters
```bash
python mm1_queue.py --lambda-rate 0.5 --mu 1.0 --duration 240 --seed 123
```

### Command-Line Arguments
- `--lambda-rate`: Arrival rate (customers/min)
- `--mu`: Service rate (customers/min)
- `--duration`: Simulation duration (minutes)
- `--seed`: Random seed for reproducibility

## Example Output

```
M/M/1 Queue Simulation
==================================================
Lambda (arrival rate): 0.8 customers/min
Mu (service rate): 1.0 customers/min
Rho (utilization): 0.800
Simulation duration: 480 minutes
Random seed: 42

Running simulation...

Simulation Results
==================================================
Total customers arrived: 353
Total customers served: 348
Average waiting time: 2.22 minutes
Average queue length: 1.63 customers
Maximum queue length: 14 customers
Server utilization: 0.684 (68.4%)
==================================================
```

## Understanding the Results

- **Rho (ρ)**: Traffic intensity = λ/μ. System is stable if ρ < 1.0
- **Server utilization**: Percentage of time the server is busy
- **Average waiting time**: Time customers spend waiting in queue (not including service)
- **Average queue length**: Average number of customers waiting in queue

## Implementation Notes

- Built with salabim discrete event simulation framework
- Uses generator-based process approach (yieldless=False)
- Global variables used for parameter sharing with component classes
- Statistics collected throughout simulation run
