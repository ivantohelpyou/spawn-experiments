"""
M/M/1 Queue Simulation with Animation using salabim.

This module extends the basic M/M/1 queue with visual animation features.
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


class MM1QueueAnimation:
    """M/M/1 Queue Simulation with Animation."""

    def __init__(
        self,
        arrival_rate: float = 0.8,
        service_rate: float = 1.0,
        duration: float = 60,
        seed: int = 42,
    ):
        """
        Initialize M/M/1 queue simulation with animation.

        Args:
            arrival_rate: Lambda - customers per minute (default: 0.8)
            service_rate: Mu - customers per minute (default: 1.0)
            duration: Simulation duration in minutes (default: 60)
            seed: Random seed for reproducibility (default: 42)
        """
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.duration = duration
        self.seed = seed

        # Calculate utilization factor (rho)
        self.rho = arrival_rate / service_rate

        # Create salabim environment
        sim.yieldless(False)
        self.env = sim.Environment(random_seed=seed, trace=False)

        # Create server resource
        self.server = sim.Resource(name="Server", capacity=1, env=self.env)

        # Initialize statistics
        self.stats = {
            "total_arrivals": 0,
            "total_served": 0,
            "total_wait_time": 0.0,
        }

    def setup_animation(self):
        """Setup animation components."""
        # Create queue display (AnimateQueue uses current environment automatically)
        self.queue_display = sim.AnimateQueue(
            queue=self.server.requesters(),
            x=100,
            y=300,
            title="Queue",
            direction="e"
        )

        # Create statistics displays (AnimateText uses current environment automatically)
        self.stat_displays = {
            'arrivals': sim.AnimateText(
                text=lambda: f"Arrivals: {self.stats['total_arrivals']}",
                x=50,
                y=550,
                fontsize=20
            ),
            'served': sim.AnimateText(
                text=lambda: f"Served: {self.stats['total_served']}",
                x=50,
                y=520,
                fontsize=20
            ),
            'queue_length': sim.AnimateText(
                text=lambda: f"Queue Length: {len(self.server.requesters())}",
                x=50,
                y=490,
                fontsize=20
            ),
            'utilization': sim.AnimateText(
                text=lambda: f"Server Util: {self.server.occupancy.mean():.2%}",
                x=50,
                y=460,
                fontsize=20
            ),
        }

    def run(self, animate=False):
        """
        Run the simulation.

        Args:
            animate: Whether to show animation (default: False)

        Returns:
            dict: Simulation results with statistics
        """
        if animate:
            self.setup_animation()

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

        # Calculate server utilization
        server_utilization = self.server.occupancy.mean()

        # Return results
        return {
            "total_arrivals": self.stats["total_arrivals"],
            "total_served": self.stats["total_served"],
            "avg_waiting_time": avg_waiting_time,
            "avg_queue_length": avg_queue_length,
            "server_utilization": server_utilization,
        }


def main():
    """Run the M/M/1 queue simulation with animation."""
    print("\nM/M/1 Queue Animation")
    print("Using salabim discrete event simulation library\n")

    # Create and run simulation with animation
    sim_obj = MM1QueueAnimation(
        arrival_rate=0.8,
        service_rate=1.0,
        duration=60,
        seed=42
    )

    results = sim_obj.run(animate=True)

    # Display results
    print("\n" + "=" * 60)
    print("SIMULATION RESULTS")
    print("=" * 60)
    print(f"Total arrivals:     {results['total_arrivals']}")
    print(f"Total served:       {results['total_served']}")
    print(f"Avg waiting time:   {results['avg_waiting_time']:.2f} minutes")
    print(f"Avg queue length:   {results['avg_queue_length']:.2f} customers")
    print(f"Server utilization: {results['server_utilization']:.2%}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
