"""
Animated M/M/1 Queue Simulation using salabim
Developed using Adaptive TDD methodology
"""

import warnings
import salabim as sim


class AnimationConfig:
    """Configuration for animation display and visual elements"""

    def __init__(
        self,
        window_width=1200,
        window_height=800,
        speed=1.0,
        background_color='white',
        queue_color='lightblue',
        server_color='lightgreen',
        customer_color='red',
        text_color='black'
    ):
        """
        Initialize animation configuration

        Args:
            window_width: Width of animation window in pixels
            window_height: Height of animation window in pixels
            speed: Animation speed multiplier (1.0 = normal)
            background_color: Background color
            queue_color: Color for queue area
            server_color: Color for server area
            customer_color: Color for customers
            text_color: Color for text
        """
        # Validate parameters
        if window_width <= 0:
            raise ValueError("window_width must be positive")
        if window_height <= 0:
            raise ValueError("window_height must be positive")
        if speed <= 0:
            raise ValueError("speed must be positive")

        self.window_width = window_width
        self.window_height = window_height
        self.speed = speed
        self.background_color = background_color
        self.queue_color = queue_color
        self.server_color = server_color
        self.customer_color = customer_color
        self.text_color = text_color

        # Calculate positions for visual elements
        # Queue area (left side, centered vertically)
        self.queue_x = window_width * 0.167  # 200 for 1200 width
        self.queue_y = window_height * 0.5   # Middle

        # Server area (center, centered vertically)
        self.server_x = window_width * 0.5   # Middle
        self.server_y = window_height * 0.5  # Middle

        # Statistics area (right side, top)
        self.stats_x = window_width * 0.75   # 900 for 1200 width
        self.stats_y = window_height * 0.125 # 100 for 800 height


class AnimatedCustomer(sim.Component):
    """A customer with animation in the M/M/1 queue"""

    def setup(self, simulation):
        """Setup customer with reference to simulation"""
        self.simulation = simulation

        # Create visual representation
        self.animation_circle = sim.AnimateCircle(
            radius=15,
            fillcolor=simulation.config.customer_color,
            linewidth=0
        )

    def process(self):
        """Customer lifecycle: arrive, wait, get served, leave"""
        # Record arrival
        self.simulation.total_arrivals += 1

        # Enter queue
        self.enter(self.simulation.queue)

        # Track max queue length
        current_queue_length = len(self.simulation.queue)
        if current_queue_length > self.simulation.max_queue_length:
            self.simulation.max_queue_length = current_queue_length

        # Request server
        self.request(self.simulation.server)

        # Leave queue, start service
        self.leave(self.simulation.queue)

        # Service time (exponential)
        service_time = self.simulation.service_time_dist.sample()
        self.hold(service_time)

        # Release server
        self.release(self.simulation.server)

        # Record served
        self.simulation.total_served += 1

        # Remove animation when leaving system
        self.animation_circle.remove()


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times"""

    def setup(self, simulation):
        """Setup generator with reference to simulation"""
        self.simulation = simulation

    def process(self):
        """Generate customers until simulation ends"""
        while True:
            # Create new customer
            AnimatedCustomer(simulation=self.simulation)

            # Wait for next arrival (exponential)
            inter_arrival_time = self.simulation.inter_arrival_dist.sample()
            self.hold(inter_arrival_time)


class AnimatedMM1Queue:
    """M/M/1 queue simulation with real-time animation"""

    def __init__(
        self,
        arrival_rate=0.8,
        service_rate=1.0,
        duration=60,
        random_seed=42,
        config=None
    ):
        """
        Initialize animated M/M/1 queue simulation

        Args:
            arrival_rate: Customer arrival rate (λ) in customers/minute
            service_rate: Service rate (μ) in customers/minute
            duration: Simulation duration in minutes
            random_seed: Random seed for reproducibility
            config: AnimationConfig object (creates default if None)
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
        self.config = config if config is not None else AnimationConfig()

        # Check system stability: ρ = λ/μ should be < 1.0
        rho = arrival_rate / service_rate
        if rho >= 1.0:
            warnings.warn(
                f"System is unstable (ρ = λ/μ = {rho:.2f} >= 1.0). "
                f"Queue will grow without bound.",
                UserWarning
            )

        # Statistics
        self.total_arrivals = 0
        self.total_served = 0
        self.max_queue_length = 0

        # Salabim components (created during setup)
        self.env = None
        self.queue = None
        self.server = None
        self.inter_arrival_dist = None
        self.service_time_dist = None

        # Animation elements (created during setup_animation)
        self.queue_animate = None
        self.server_rect = None
        self.arrivals_text = None
        self.queue_length_text = None
        self.served_text = None
        self.utilization_text = None
        self.title_text = None
        self.queue_label = None
        self.server_label = None

    def setup(self):
        """Setup simulation environment and components"""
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

        # Initialize statistics
        self.total_arrivals = 0
        self.total_served = 0
        self.max_queue_length = 0

    def setup_animation(self):
        """Setup animation visual elements"""
        config = self.config

        # Create title
        self.title_text = sim.AnimateText(
            text='M/M/1 Queue Simulation',
            x=config.window_width / 2,
            y=config.window_height - 50,
            font='',
            fontsize=30,
            anchor='c',
            textcolor=config.text_color
        )

        # Create queue area
        self.queue_animate = sim.AnimateQueue(
            queue=self.queue,
            x=config.queue_x,
            y=config.queue_y,
            direction='e',
            title='Queue'
        )

        # Create queue label
        self.queue_label = sim.AnimateText(
            text='Waiting Queue',
            x=config.queue_x,
            y=config.queue_y + 100,
            font='',
            fontsize=16,
            anchor='c',
            textcolor=config.text_color
        )

        # Create server area (rectangle)
        self.server_rect = sim.AnimateRectangle(
            spec=(config.server_x - 50, config.server_y - 50,
                  config.server_x + 50, config.server_y + 50),
            fillcolor=config.server_color,
            linewidth=2
        )

        # Create server label
        self.server_label = sim.AnimateText(
            text='Server',
            x=config.server_x,
            y=config.server_y + 100,
            font='',
            fontsize=16,
            anchor='c',
            textcolor=config.text_color
        )

        # Create statistics display
        stats_x = config.stats_x
        stats_y = config.stats_y

        # Statistics labels and values
        self.arrivals_text = sim.AnimateText(
            text=lambda: f'Arrivals: {self.total_arrivals}',
            x=stats_x,
            y=stats_y,
            font='',
            fontsize=16,
            anchor='w',
            textcolor=config.text_color
        )

        self.queue_length_text = sim.AnimateText(
            text=lambda: f'Queue Length: {len(self.queue)}',
            x=stats_x,
            y=stats_y + 30,
            font='',
            fontsize=16,
            anchor='w',
            textcolor=config.text_color
        )

        self.served_text = sim.AnimateText(
            text=lambda: f'Served: {self.total_served}',
            x=stats_x,
            y=stats_y + 60,
            font='',
            fontsize=16,
            anchor='w',
            textcolor=config.text_color
        )

        self.utilization_text = sim.AnimateText(
            text=lambda: f'Utilization: {self.server.occupancy.mean():.2%}',
            x=stats_x,
            y=stats_y + 90,
            font='',
            fontsize=16,
            anchor='w',
            textcolor=config.text_color
        )

    def get_current_stats(self):
        """Get current simulation statistics"""
        stats = {
            'arrivals': self.total_arrivals,
            'queue_length': len(self.queue) if self.queue else 0,
            'served': self.total_served,
            'utilization': self.server.occupancy.mean() if self.server else 0.0
        }
        return stats

    def format_stats_text(self, stats):
        """Format statistics as text string"""
        return f"""Arrivals: {stats['arrivals']}
Queue Length: {stats['queue_length']}
Served: {stats['served']}
Utilization: {stats['utilization']:.2%}"""

    def run(self, animate=True):
        """
        Run the simulation

        Args:
            animate: If True, show animation (default). If False, run headless.
        """
        # Setup if not already done
        if self.env is None:
            self.setup()

        # Setup animation if requested
        if animate:
            self.setup_animation()

        # Start customer generator
        CustomerGenerator(simulation=self)

        # Run simulation
        if animate:
            self.env.animate(True)
            self.env.modelname('M/M/1 Queue')
            self.env.background_color(self.config.background_color)
            self.env.speed(self.config.speed)

        self.env.run(till=self.duration)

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
  Avg Queue Length:     {self.queue.length.mean():.4f} customers
  Server Utilization:   {self.server.occupancy.mean():.4f} ({self.server.occupancy.mean()*100:.2f}%)
  Max Queue Length:     {self.max_queue_length}

{'='*60}
"""
        return result


if __name__ == "__main__":
    # Run simulation with animation
    print("Starting M/M/1 Queue Animation...")
    print("Parameters: λ=0.8, μ=1.0, duration=60 minutes")
    print("Close the animation window to see final results.\n")

    simulation = AnimatedMM1Queue(
        arrival_rate=0.8,
        service_rate=1.0,
        duration=60,
        random_seed=42
    )
    simulation.run(animate=True)
    print(simulation.display_results())
