"""
M/M/1 Queue Simulation using salabim

This module implements a single-server queueing system simulation with:
- Exponential inter-arrival times (Poisson arrivals)
- Exponential service times
- Comprehensive statistics collection
- Parameter validation

Author: Claude (Specification-Driven Method)
Date: 2025-10-18
"""

import sys
import warnings
from typing import Dict, Optional
import salabim as sim


class SimulationStats:
    """Centralized statistics collection for the simulation."""

    def __init__(self):
        """Initialize statistics counters."""
        self.customers_arrived = 0
        self.customers_served = 0
        self.waiting_times = []  # List of individual waiting times
        self.service_times = []  # List of actual service times
        self.server_busy_time = 0.0

    def record_arrival(self):
        """Record customer arrival event."""
        self.customers_arrived += 1

    def record_service_complete(self, waiting_time: float, service_time: float):
        """
        Record service completion event.

        Args:
            waiting_time: Time customer waited in queue
            service_time: Time customer spent being served
        """
        self.customers_served += 1
        self.waiting_times.append(waiting_time)
        self.service_times.append(service_time)
        self.server_busy_time += service_time

    def get_avg_waiting_time(self) -> float:
        """Calculate average waiting time."""
        return sum(self.waiting_times) / len(self.waiting_times) if self.waiting_times else 0.0

    def get_avg_service_time(self) -> float:
        """Calculate average service time."""
        return sum(self.service_times) / len(self.service_times) if self.service_times else 0.0

    def get_server_utilization(self, sim_time: float) -> float:
        """
        Calculate server utilization.

        Args:
            sim_time: Total simulation time

        Returns:
            Server utilization as a fraction (0-1)
        """
        return self.server_busy_time / sim_time if sim_time > 0 else 0.0


class Customer(sim.Component):
    """Individual customer entity in the queueing system."""

    def __init__(
        self,
        customer_id: int,
        server_queue: sim.Queue,
        service_rate: float,
        stats: SimulationStats,
        *args,
        **kwargs
    ):
        """
        Initialize customer.

        Args:
            customer_id: Unique customer identifier
            server_queue: Queue to enter for service
            service_rate: μ (customers per minute)
            stats: SimulationStats object for recording
        """
        super().__init__(*args, **kwargs)
        self.customer_id = customer_id
        self.server_queue = server_queue
        self.service_rate = service_rate
        self.stats = stats
        self.arrival_time = None

    def process(self):
        """
        Customer lifecycle process:
        1. Record arrival time
        2. Enter server queue
        3. Wait for service
        4. Get served
        5. Record statistics and exit
        """
        # Record arrival time
        self.arrival_time = self.env.now()

        # Enter the queue
        self.enter(self.server_queue)

        # Wait to be served (passivate until server activates us)
        self.passivate()

        # Now being served - calculate waiting time
        service_start_time = self.env.now()
        waiting_time = service_start_time - self.arrival_time

        # Generate service time from exponential distribution
        service_time = sim.Exponential(mean=1/self.service_rate).sample()

        # Hold (serve) for the service time
        self.hold(service_time)

        # Service complete - record statistics
        self.stats.record_service_complete(waiting_time, service_time)


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times."""

    def __init__(
        self,
        arrival_rate: float,
        service_rate: float,
        server_queue: sim.Queue,
        stats: SimulationStats,
        *args,
        **kwargs
    ):
        """
        Initialize customer generator.

        Args:
            arrival_rate: λ (customers per minute)
            service_rate: μ (customers per minute) - passed to customers
            server_queue: Queue where customers will wait
            stats: SimulationStats object for recording
        """
        super().__init__(*args, **kwargs)
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.server_queue = server_queue
        self.stats = stats
        self.customer_count = 0

    def process(self):
        """
        Generate customers continuously:
        1. Wait for exponential inter-arrival time
        2. Create new customer
        3. Record arrival
        4. Repeat
        """
        while True:
            # Wait for next arrival (exponential inter-arrival time)
            inter_arrival_time = sim.Exponential(mean=1/self.arrival_rate).sample()
            self.hold(inter_arrival_time)

            # Create new customer
            self.customer_count += 1
            Customer(
                customer_id=self.customer_count,
                server_queue=self.server_queue,
                service_rate=self.service_rate,
                stats=self.stats,
                name=f"Customer.{self.customer_count}"
            )

            # Record arrival
            self.stats.record_arrival()


class Server(sim.Component):
    """Server process that serves customers from the queue."""

    def __init__(
        self,
        server_queue: sim.Queue,
        *args,
        **kwargs
    ):
        """
        Initialize server.

        Args:
            server_queue: Queue to serve customers from
        """
        super().__init__(*args, **kwargs)
        self.server_queue = server_queue

    def process(self):
        """
        Server process loop:
        1. Wait for customer in queue
        2. Remove customer from queue
        3. Activate customer to start service
        4. Wait for customer to complete service
        5. Repeat
        """
        while True:
            # Wait until there's a customer in the queue
            while len(self.server_queue) == 0:
                self.passivate()

            # Get next customer from queue
            customer = self.server_queue.pop()

            # Activate the customer to start their service process
            customer.activate()

            # Wait a tiny amount to let the customer process
            # (In salabim, the customer component handles its own service time)
            self.passivate()


class QueueMonitor(sim.Component):
    """Monitor to wake up server when customers arrive."""

    def __init__(
        self,
        server_queue: sim.Queue,
        server: Server,
        *args,
        **kwargs
    ):
        """
        Initialize queue monitor.

        Args:
            server_queue: Queue to monitor
            server: Server to activate when customers arrive
        """
        super().__init__(*args, **kwargs)
        self.server_queue = server_queue
        self.server = server

    def process(self):
        """
        Monitor the queue and wake up server when needed.
        """
        while True:
            # Wait for queue state change
            self.hold(0.001)  # Small polling interval

            # If queue has customers and server is passive, activate server
            if len(self.server_queue) > 0 and self.server.ispassive():
                self.server.activate()


def validate_parameters(
    arrival_rate: float,
    service_rate: float,
    sim_duration: float,
    random_seed: int
) -> float:
    """
    Validate simulation parameters.

    Args:
        arrival_rate: λ (customers per minute)
        service_rate: μ (customers per minute)
        sim_duration: Simulation duration in minutes
        random_seed: Random seed for reproducibility

    Returns:
        Traffic intensity (ρ)

    Raises:
        ValueError: If any parameter is invalid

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

    # Calculate traffic intensity
    rho = arrival_rate / service_rate

    # Warn if system is unstable
    if rho >= 1.0:
        warnings.warn(
            f"Traffic intensity ρ = {rho:.3f} >= 1.0. "
            f"System is unstable - queue will grow unbounded!",
            UserWarning
        )

    return rho


def calculate_theoretical_metrics(arrival_rate: float, service_rate: float) -> Dict[str, float]:
    """
    Calculate theoretical M/M/1 queue metrics.

    Args:
        arrival_rate: λ (customers per minute)
        service_rate: μ (customers per minute)

    Returns:
        Dictionary with theoretical metrics
    """
    rho = arrival_rate / service_rate

    if rho >= 1.0:
        # Unstable system - theoretical metrics are infinite
        return {
            'L': float('inf'),
            'W': float('inf'),
            'Lq': float('inf'),
            'Wq': float('inf'),
            'rho': rho
        }

    # M/M/1 formulas
    L = rho / (1 - rho)  # Average number in system
    W = 1 / (service_rate - arrival_rate)  # Average time in system
    Lq = (rho ** 2) / (1 - rho)  # Average number in queue
    Wq = rho / (service_rate - arrival_rate)  # Average time in queue

    return {
        'L': L,
        'W': W,
        'Lq': Lq,
        'Wq': Wq,
        'rho': rho
    }


def format_output(
    results: Dict,
    arrival_rate: float,
    service_rate: float,
    sim_duration: float,
    random_seed: int,
    rho: float
) -> str:
    """
    Format simulation results for console output.

    Args:
        results: Simulation results dictionary
        arrival_rate: λ (customers per minute)
        service_rate: μ (customers per minute)
        sim_duration: Simulation duration
        random_seed: Random seed used
        rho: Traffic intensity

    Returns:
        Formatted output string
    """
    # Calculate theoretical metrics
    theoretical = calculate_theoretical_metrics(arrival_rate, service_rate)

    # System status
    status = "STABLE (ρ < 1.0)" if rho < 1.0 else "UNSTABLE (ρ >= 1.0)"

    # Build output
    output = []
    output.append("=" * 80)
    output.append("M/M/1 QUEUE SIMULATION RESULTS".center(80))
    output.append("=" * 80)
    output.append("")

    # Simulation parameters
    output.append("SIMULATION PARAMETERS")
    output.append(f"  Arrival Rate (λ):           {arrival_rate:.3f} customers/min")
    output.append(f"  Service Rate (μ):           {service_rate:.3f} customers/min")
    output.append(f"  Traffic Intensity (ρ):      {rho:.3f}")
    output.append(f"  Simulation Duration:        {sim_duration:.2f} minutes")
    output.append(f"  Random Seed:                {random_seed}")
    output.append(f"  System Status:              {status}")
    output.append("")

    # Performance metrics
    output.append("PERFORMANCE METRICS")
    output.append(f"  Total Customers Arrived:    {results['customers_arrived']}")
    output.append(f"  Total Customers Served:     {results['customers_served']}")
    output.append(f"  Customers in System:        {results['customers_arrived'] - results['customers_served']}")
    output.append("")

    # Queue statistics
    output.append("QUEUE STATISTICS")
    output.append(f"  Average Waiting Time:       {results['avg_waiting_time']:.2f} minutes")
    output.append(f"  Average Queue Length:       {results['avg_queue_length']:.2f} customers")
    output.append(f"  Maximum Queue Length:       {results['max_queue_length']} customers")
    output.append("")

    # Server statistics
    output.append("SERVER STATISTICS")
    output.append(f"  Server Utilization:         {results['server_utilization']*100:.1f}%")
    output.append(f"  Idle Time:                  {(1-results['server_utilization'])*100:.1f}%")
    output.append(f"  Average Service Time:       {results['avg_service_time']:.2f} minutes (theoretical: {1/service_rate:.2f})")
    output.append("")

    # Theoretical comparison
    output.append("THEORETICAL COMPARISON (M/M/1 Formulas)")
    if theoretical['L'] != float('inf'):
        output.append(f"  Expected Queue Length (L):  {theoretical['L']:.2f} customers")
        output.append(f"  Expected Wait Time (W):     {theoretical['W']:.2f} minutes")
        output.append(f"  Expected Utilization (ρ):   {theoretical['rho']*100:.1f}%")
    else:
        output.append(f"  System is unstable - theoretical metrics are infinite")
    output.append("")

    output.append("=" * 80)
    output.append("Simulation completed successfully.")
    output.append("=" * 80)

    return "\n".join(output)


def run_mm1_simulation(
    arrival_rate: float = 0.8,
    service_rate: float = 1.0,
    sim_duration: float = 480.0,
    random_seed: int = 42,
    verbose: bool = True
) -> Dict:
    """
    Run M/M/1 queue simulation.

    Args:
        arrival_rate: λ (customers per minute)
        service_rate: μ (customers per minute)
        sim_duration: Simulation duration in minutes
        random_seed: Random seed for reproducibility
        verbose: If True, print results to console

    Returns:
        Dictionary containing simulation results:
            - customers_arrived: int
            - customers_served: int
            - avg_waiting_time: float (minutes)
            - avg_queue_length: float
            - max_queue_length: int
            - server_utilization: float (0-1)
            - simulation_time: float (minutes)
            - traffic_intensity: float (ρ)
            - avg_service_time: float (minutes)
            - theoretical_L: float
            - theoretical_W: float
    """
    # Validate parameters
    rho = validate_parameters(arrival_rate, service_rate, sim_duration, random_seed)

    # Initialize simulation environment
    env = sim.Environment(random_seed=random_seed, trace=False)

    # Create statistics collector
    stats = SimulationStats()

    # Create queue
    server_queue = sim.Queue(name="ServerQueue")

    # Create server
    server = Server(server_queue=server_queue, name="Server")

    # Create queue monitor to wake up server
    monitor = QueueMonitor(server_queue=server_queue, server=server, name="QueueMonitor")

    # Create customer generator
    generator = CustomerGenerator(
        arrival_rate=arrival_rate,
        service_rate=service_rate,
        server_queue=server_queue,
        stats=stats,
        name="CustomerGenerator"
    )

    # Run simulation
    env.run(till=sim_duration)

    # Collect results
    theoretical = calculate_theoretical_metrics(arrival_rate, service_rate)

    results = {
        'customers_arrived': stats.customers_arrived,
        'customers_served': stats.customers_served,
        'avg_waiting_time': stats.get_avg_waiting_time(),
        'avg_queue_length': server_queue.length.mean(),
        'max_queue_length': int(server_queue.length.maximum()),
        'server_utilization': stats.get_server_utilization(sim_duration),
        'simulation_time': sim_duration,
        'traffic_intensity': rho,
        'avg_service_time': stats.get_avg_service_time(),
        'theoretical_L': theoretical['L'],
        'theoretical_W': theoretical['W']
    }

    # Print results if verbose
    if verbose:
        output = format_output(
            results=results,
            arrival_rate=arrival_rate,
            service_rate=service_rate,
            sim_duration=sim_duration,
            random_seed=random_seed,
            rho=rho
        )
        print(output)

    return results


def main():
    """Main entry point for the simulation."""
    try:
        # Run simulation with default parameters
        results = run_mm1_simulation(
            arrival_rate=0.8,
            service_rate=1.0,
            sim_duration=480.0,
            random_seed=42,
            verbose=True
        )

        return 0

    except ValueError as e:
        print(f"Parameter Error: {e}", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"Simulation Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
