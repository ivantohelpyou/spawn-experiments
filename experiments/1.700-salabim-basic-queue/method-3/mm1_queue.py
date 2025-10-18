"""
M/M/1 Queue Simulation using salabim discrete event simulation library.

This module implements a basic M/M/1 queue with:
- Exponential inter-arrival times (λ)
- Single server with exponential service times (μ)
- Statistics collection
"""
import salabim as sim


class Customer(sim.Component):
    """Customer component that arrives, waits in queue, gets served, and leaves."""

    def setup(self, sim_object):
        """Setup customer with simulation object reference."""
        self.sim_object = sim_object

    def process(self):
        """Customer lifecycle."""
        arrival_time = self.env.now()
        self.sim_object.stats["total_arrivals"] += 1

        # Enter queue
        yield self.request(self.sim_object.server)

        # Record waiting time
        wait_time = self.env.now() - arrival_time
        self.sim_object.stats["total_wait_time"] += wait_time
        self.sim_object.stats["wait_times"].append(wait_time)

        # Service
        service_time = self.sim_object.env.Exponential(1 / self.sim_object.service_rate).sample()
        yield self.hold(service_time)

        # Release server and leave
        self.release(self.sim_object.server)
        self.sim_object.stats["total_served"] += 1


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times."""

    def setup(self, sim_object):
        """Setup generator with simulation object reference."""
        self.sim_object = sim_object

    def process(self):
        """Generate customers."""
        while True:
            Customer(sim_object=self.sim_object)
            inter_arrival_time = self.env.Exponential(1 / self.sim_object.arrival_rate).sample()
            yield self.hold(inter_arrival_time)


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

        # Create salabim environment
        sim.yieldless(False)  # Enable yield-based process model
        self.env = sim.Environment(random_seed=seed, trace=False)

        # Create server resource
        self.server = sim.Resource(name="Server", capacity=1, env=self.env)

        # Initialize statistics
        self.stats = {
            "total_arrivals": 0,
            "total_served": 0,
            "total_wait_time": 0.0,
            "wait_times": [],
        }

    def run(self):
        """
        Run the simulation.

        Returns:
            dict: Simulation results with statistics
        """
        # Create customer generator
        CustomerGenerator(sim_object=self)

        # Run simulation for specified duration
        self.env.run(till=self.duration)

        # Calculate statistics
        avg_waiting_time = (
            self.stats["total_wait_time"] / self.stats["total_arrivals"]
            if self.stats["total_arrivals"] > 0
            else 0.0
        )

        # Calculate average queue length using queue length monitor
        avg_queue_length = self.server.requesters().length.mean()
        max_queue_length = int(self.server.requesters().length.maximum())

        # Calculate server utilization
        server_utilization = self.server.occupancy.mean()

        # Return results
        return {
            "total_arrivals": self.stats["total_arrivals"],
            "total_served": self.stats["total_served"],
            "avg_waiting_time": avg_waiting_time,
            "avg_queue_length": avg_queue_length,
            "server_utilization": server_utilization,
            "max_queue_length": max_queue_length,
        }

    def print_results(self, results):
        """
        Print simulation results in a formatted way.

        Args:
            results: Dictionary of simulation results
        """
        print("\n" + "=" * 60)
        print("M/M/1 QUEUE SIMULATION RESULTS")
        print("=" * 60)
        print(f"\nSimulation Parameters:")
        print(f"  Arrival rate (λ):      {self.arrival_rate:.2f} customers/min")
        print(f"  Service rate (μ):      {self.service_rate:.2f} customers/min")
        print(f"  Utilization (ρ):       {self.rho:.2f}")
        print(f"  Duration:              {self.duration:.0f} minutes")
        print(f"  Random seed:           {self.seed}")

        print(f"\nSimulation Results:")
        print(f"  Total arrivals:        {results['total_arrivals']}")
        print(f"  Total served:          {results['total_served']}")
        print(f"  Avg waiting time:      {results['avg_waiting_time']:.2f} minutes")
        print(f"  Avg queue length:      {results['avg_queue_length']:.2f} customers")
        print(f"  Max queue length:      {results['max_queue_length']} customers")
        print(f"  Server utilization:    {results['server_utilization']:.2%}")
        print("=" * 60 + "\n")


def main():
    """Run the M/M/1 queue simulation with default parameters."""
    print("\nM/M/1 Queue Simulation")
    print("Using salabim discrete event simulation library\n")

    # Create and run simulation
    sim_obj = MM1QueueSimulation(
        arrival_rate=0.8, service_rate=1.0, duration=480, seed=42
    )

    results = sim_obj.run()

    # Display results
    sim_obj.print_results(results)


if __name__ == "__main__":
    main()
