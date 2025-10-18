"""
M/M/1 Queue Simulation using salabim discrete event simulation library.

This module implements a basic M/M/1 queue with:
- Exponential inter-arrival times (λ)
- Single server with exponential service times (μ)
- Statistics collection
"""
import salabim as sim


class MM1QueueSimulation:
    """M/M/1 Queue Simulation."""

    def __init__(
        self,
        arrival_rate: float = 0.8,
        service_rate: float = 1.0,
        duration: float = 480,
        seed: int = 42,
    ):
        """
        Initialize M/M/1 queue simulation.

        Args:
            arrival_rate: Lambda - customers per minute (default: 0.8)
            service_rate: Mu - customers per minute (default: 1.0)
            duration: Simulation duration in minutes (default: 480)
            seed: Random seed for reproducibility (default: 42)
        """
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.duration = duration
        self.seed = seed

        # Calculate utilization factor (rho)
        self.rho = arrival_rate / service_rate

        # Warn if system is unstable
        if self.rho >= 1.0:
            print(f"WARNING: System is unstable (ρ = {self.rho:.2f} >= 1.0)")
            print("Queue will grow without bound!")
