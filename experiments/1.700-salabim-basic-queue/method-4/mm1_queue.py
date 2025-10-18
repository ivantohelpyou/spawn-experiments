"""
M/M/1 Queue Simulation using salabim
"""

import warnings
import salabim as sim


class Customer(sim.Component):
    """A customer arriving at the queue"""

    def process(self):
        """Customer lifecycle: arrive, wait, get served, leave"""
        # Get simulation reference from environment
        simulation = self.env().simulation

        # Record arrival
        simulation.total_arrivals += 1

        # Enter queue
        self.enter(simulation.queue)

        # Track max queue length
        current_queue_length = len(simulation.queue)
        if current_queue_length > simulation.max_queue_length:
            simulation.max_queue_length = current_queue_length

        # Request server
        self.request(simulation.server)

        # Leave queue, start service
        self.leave(simulation.queue)

        # Service time (exponential)
        service_time = simulation.service_time_dist.sample()
        self.hold(service_time)

        # Release server
        self.release(simulation.server)

        # Record served
        simulation.total_served += 1


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times"""

    def process(self):
        """Generate customers until simulation ends"""
        while True:
            # Create new customer
            Customer()

            # Wait for next arrival (exponential)
            simulation = self.env().simulation
            inter_arrival_time = simulation.inter_arrival_dist.sample()
            self.hold(inter_arrival_time)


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

        # Salabim environment (created during run)
        self.env = None
        self.queue = None
        self.server = None
        self.inter_arrival_dist = None
        self.service_time_dist = None

    def run(self):
        """Run the simulation"""
        # Create salabim environment
        self.env = sim.Environment(random_seed=self.random_seed, trace=False)

        # Store reference to simulation in environment for components to access
        self.env.simulation = self

        # Create queue and server
        self.queue = sim.Queue('customer_queue')
        self.server = sim.Resource('server', capacity=1)

        # Create distributions (mean inter-arrival = 1/λ, mean service = 1/μ)
        mean_inter_arrival = 1.0 / self.arrival_rate
        mean_service_time = 1.0 / self.service_rate

        self.inter_arrival_dist = sim.Exponential(mean=mean_inter_arrival)
        self.service_time_dist = sim.Exponential(mean=mean_service_time)

        # Store distributions and queue in env for components to access
        self.env.inter_arrival_dist = self.inter_arrival_dist
        self.env.service_time_dist = self.service_time_dist
        self.env.queue = self.queue
        self.env.server = self.server
        self.env.total_arrivals = 0
        self.env.total_served = 0
        self.env.max_queue_length = 0

        # Start customer generator
        CustomerGenerator()

        # Run simulation
        self.env.run(till=self.duration)

        # Collect statistics
        self.total_arrivals = self.env.total_arrivals
        self.total_served = self.env.total_served
        self.max_queue_length = self.env.max_queue_length

        # Calculate averages
        if self.total_served > 0:
            # Average waiting time from queue statistics
            self.avg_waiting_time = self.queue.length_of_stay.mean()

            # Average queue length
            self.avg_queue_length = self.queue.length.mean()

            # Server utilization
            self.server_utilization = self.server.occupancy.mean()

        return self

    def display_results(self):
        """Display simulation results in a formatted string"""
        rho = self.arrival_rate / self.service_rate

        result = f"""
{'='*60}
M/M/1 Queue Simulation Results
{'='*60}

Parameters:
  Arrival rate (λ):     {self.arrival_rate:.2f} customers/min
  Service rate (μ):     {self.service_rate:.2f} customers/min
  Utilization (ρ):      {rho:.2f}
  Duration:             {self.duration:.0f} minutes
  Random seed:          {self.random_seed}

Results:
  Total Arrivals:       {self.total_arrivals}
  Total Served:         {self.total_served}
  Avg Waiting Time:     {self.avg_waiting_time:.4f} minutes
  Avg Queue Length:     {self.avg_queue_length:.4f} customers
  Server Utilization:   {self.server_utilization:.4f} ({self.server_utilization*100:.2f}%)
  Max Queue Length:     {self.max_queue_length}

{'='*60}
"""
        return result
