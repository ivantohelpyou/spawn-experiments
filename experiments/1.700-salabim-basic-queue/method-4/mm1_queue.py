"""
M/M/1 Queue Simulation using salabim
"""

import warnings
import salabim as sim


class MM1QueueSimulation:
    """M/M/1 queue simulation with exponential arrivals and service"""

    def __init__(
        self,
        arrival_rate=0.8,
        service_rate=1.0,
        duration=480,
        random_seed=42
    ):
        """
        Initialize M/M/1 queue simulation

        Args:
            arrival_rate: Customer arrival rate (λ) in customers/minute
            service_rate: Service rate (μ) in customers/minute
            duration: Simulation duration in minutes
            random_seed: Random seed for reproducibility
        """
        # Validate parameters
        if arrival_rate <= 0:
            raise ValueError("arrival_rate must be positive")
        if service_rate <= 0:
            raise ValueError("service_rate must be positive")
        if duration <= 0:
            raise ValueError("duration must be positive")

        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.duration = duration
        self.random_seed = random_seed

        # Check system stability: ρ = λ/μ should be < 1.0
        rho = arrival_rate / service_rate
        if rho >= 1.0:
            warnings.warn(
                f"System is unstable (ρ = λ/μ = {rho:.2f} >= 1.0). "
                f"Queue will grow without bound.",
                UserWarning
            )

        # Statistics (will be populated after run)
        self.total_arrivals = 0
        self.total_served = 0
        self.avg_waiting_time = 0.0
        self.avg_queue_length = 0.0
        self.server_utilization = 0.0
        self.max_queue_length = 0
