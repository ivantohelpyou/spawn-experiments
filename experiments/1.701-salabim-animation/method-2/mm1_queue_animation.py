#!/usr/bin/env python3
"""
M/M/1 Queue Animation
Experiment 1.701 - Method 2 (Specification-Driven)

Animated visualization of an M/M/1 queueing system with real-time statistics.
Built against comprehensive animation design specifications.
"""

import salabim as sim


# =============================================================================
# CONFIGURATION PARAMETERS (Per Specification Section 9)
# =============================================================================

# Simulation Parameters
LAMBDA = 0.8            # Arrival rate (customers/minute)
MU = 1.0                # Service rate (customers/minute)
DURATION = 60           # Simulation time (minutes)
RANDOM_SEED = 42        # For reproducibility

# Animation Parameters
ANIMATION_SPEED = 1.0   # Speed multiplier
CANVAS_WIDTH = 1400     # Pixels
CANVAS_HEIGHT = 800     # Pixels

# Visual Parameters
CUSTOMER_RADIUS = 15    # Pixels
CUSTOMER_SPACING = 40   # Pixels between centers
SERVER_WIDTH = 150      # Pixels
SERVER_HEIGHT = 120     # Pixels

# Color Palette (Per Specification Section 8)
COLOR_CUSTOMER = "#4A90E2"          # Sky Blue
COLOR_CUSTOMER_BORDER = "#2E5C8A"   # Dark Blue
COLOR_SERVER_IDLE = "#90EE90"       # Light Green
COLOR_SERVER_BUSY = "#FFA500"       # Orange
COLOR_SERVER_BORDER = "#228B22"     # Dark Green
COLOR_BACKGROUND = "#F5F5F5"        # Light Gray
COLOR_TEXT_PRIMARY = "#333333"      # Dark Gray
COLOR_TEXT_SECONDARY = "#666666"    # Medium Gray


# =============================================================================
# CUSTOMER COMPONENT
# =============================================================================

class Customer(sim.Component):
    """
    Represents a customer in the M/M/1 queue.
    Handles arrival, queueing, service, and departure.
    """

    customer_count = 0  # Class variable for customer IDs

    def setup(self):
        """Initialize customer with unique ID."""
        Customer.customer_count += 1
        self.id = Customer.customer_count

    def animation_objects(self, q):
        """
        Define visual representation of customer.
        Per Specification Section 3.1: Circle, 30px diameter, sky blue.
        """
        size_x = CUSTOMER_RADIUS * 2
        size_y = CUSTOMER_RADIUS * 2

        # Customer is a circle with ID label
        sim.AnimateCircle(
            radius=CUSTOMER_RADIUS,
            fillcolor=COLOR_CUSTOMER,
            linecolor=COLOR_CUSTOMER_BORDER,
            linewidth=2,
            parent=self,
        )
        sim.AnimateText(
            text=str(self.id),
            fontsize=10,
            textcolor="white",
            parent=self,
        )

    def process(self):
        """
        Customer lifecycle: Arrive → Queue → Service → Depart
        Per Specification Section 4.
        """
        # Record arrival time
        arrival_time = self.env.now()

        # Enter the queue
        self.enter(queue)

        # Wait for service
        self.passivate()

        # Record queue exit time (service start)
        service_start = self.env.now()
        wait_time = service_start - arrival_time

        # Update statistics
        env.total_wait_time += wait_time
        env.customers_served += 1

        # Service time (exponential distribution)
        service_time = self.env.Exponential(1/MU).sample()
        self.hold(service_time)

        # Depart (component automatically removed)


# =============================================================================
# SERVER COMPONENT
# =============================================================================

class Server(sim.Component):
    """
    Server that processes customers from the queue.
    Single server for M/M/1 system.
    """

    def setup(self):
        """Initialize server state tracking."""
        self.is_busy = False

    def process(self):
        """
        Continuously serve customers from the queue.
        Per Specification Section 4.3: Queue → Service → Departure flow.
        """
        while True:
            if len(queue) == 0:
                # Server idle, wait for customer
                self.is_busy = False
                self.passivate()
            else:
                # Get next customer from queue
                self.is_busy = True
                customer = queue.pop()
                customer.activate()

                # Wait while customer is being served
                # (Customer holds for service time, server waits)
                self.passivate()


# =============================================================================
# CUSTOMER GENERATOR
# =============================================================================

class CustomerGenerator(sim.Component):
    """
    Generates customer arrivals according to Poisson process.
    Per Specification Section 9.1: λ = 0.8 customers/minute default.
    """

    def process(self):
        """Generate customers with exponential inter-arrival times."""
        while True:
            # Inter-arrival time (exponential distribution)
            inter_arrival_time = self.env.Exponential(1/LAMBDA).sample()
            self.hold(inter_arrival_time)

            # Create and activate new customer
            Customer()


# =============================================================================
# ANIMATION SETUP
# =============================================================================

def setup_animation(env):
    """
    Configure animation layout per Specification Sections 2 and 3.
    Sets up visual zones, statistics panel, and interactive elements.
    """

    # Background (Per Spec 2.1)
    env.background_color(COLOR_BACKGROUND)

    # Title (Per Spec 3.6)
    sim.AnimateText(
        text="M/M/1 Queue Animation",
        x=CANVAS_WIDTH // 2,
        y=40,
        fontsize=28,
        font="arial",
        textcolor=COLOR_TEXT_PRIMARY,
        anchor="center",
        screen_coordinates=True,
    )

    # Arrival Zone (Per Spec 3.4)
    sim.AnimateText(
        text="→",
        x=75,
        y=275,
        fontsize=60,
        textcolor="#4CAF50",
        anchor="center",
        screen_coordinates=True,
    )
    sim.AnimateText(
        text="ARRIVALS",
        x=75,
        y=320,
        fontsize=12,
        textcolor=COLOR_TEXT_SECONDARY,
        anchor="n",
        screen_coordinates=True,
    )

    # Queue Container (Per Spec 3.2)
    sim.AnimateRectangle(
        spec=(200, 200, 800, 350),
        fillcolor="white",
        linecolor="#999999",
        linewidth=2,
        screen_coordinates=True,
    )
    sim.AnimateText(
        text="QUEUE",
        x=500,
        y=180,
        fontsize=14,
        font="arial",
        textcolor=COLOR_TEXT_SECONDARY,
        anchor="center",
        screen_coordinates=True,
    )

    # Queue Animation (Per Spec 7.1)
    sim.AnimateQueue(
        queue=queue,
        x=220,
        y=275,
        direction="e",
        id="queue",
        max_length=14,
        screen_coordinates=True,
    )

    # Server (Per Spec 3.3)
    # Server box that changes color based on state
    sim.AnimateRectangle(
        spec=(850, 220, 1000, 340),
        fillcolor=lambda: COLOR_SERVER_BUSY if server.is_busy else COLOR_SERVER_IDLE,
        linecolor=COLOR_SERVER_BORDER,
        linewidth=3,
        screen_coordinates=True,
    )
    sim.AnimateText(
        text="SERVER",
        x=925,
        y=230,
        fontsize=14,
        font="arial",
        textcolor=COLOR_TEXT_PRIMARY,
        anchor="n",
        screen_coordinates=True,
    )

    # Departure Zone (Per Spec 3.5)
    sim.AnimateText(
        text="→",
        x=1150,
        y=275,
        fontsize=60,
        textcolor="#F44336",
        anchor="center",
        screen_coordinates=True,
    )
    sim.AnimateText(
        text="DEPARTURES",
        x=1150,
        y=320,
        fontsize=12,
        textcolor=COLOR_TEXT_SECONDARY,
        anchor="n",
        screen_coordinates=True,
    )

    # Statistics Panel (Per Spec 3.7)
    setup_statistics_panel(env)

    # Control Hints (Per Spec 6.1)
    sim.AnimateText(
        text="Controls: SPACE=Pause | +/-=Speed | R=Reset | Q=Quit",
        x=CANVAS_WIDTH // 2,
        y=CANVAS_HEIGHT - 20,
        fontsize=11,
        textcolor=COLOR_TEXT_SECONDARY,
        anchor="center",
        screen_coordinates=True,
    )


def setup_statistics_panel(env):
    """
    Create statistics panel with 8 metrics in 2×4 grid.
    Per Specification Section 3.7.
    """

    # Panel position and layout
    panel_x_start = 100
    panel_y_start = 550
    box_width = 250
    box_height = 75
    spacing = 50

    # Helper function to create stat box
    def create_stat_box(row, col, label, value_lambda):
        x = panel_x_start + col * (box_width + spacing)
        y = panel_y_start + row * (box_height + spacing)

        # Box background
        sim.AnimateRectangle(
            spec=(x, y, x + box_width, y + box_height),
            fillcolor="white",
            linecolor="#DDDDDD",
            linewidth=1,
            screen_coordinates=True,
        )

        # Label (top)
        sim.AnimateText(
            text=label,
            x=x + box_width // 2,
            y=y + 15,
            fontsize=12,
            textcolor=COLOR_TEXT_SECONDARY,
            anchor="center",
            screen_coordinates=True,
        )

        # Value (center)
        sim.AnimateText(
            text=value_lambda,
            x=x + box_width // 2,
            y=y + 45,
            fontsize=20,
            font="arial",
            textcolor=COLOR_CUSTOMER_BORDER,
            anchor="center",
            screen_coordinates=True,
        )

    # Row 1: Real-time metrics
    create_stat_box(0, 0, "Total Arrivals", lambda: f"{Customer.customer_count}")
    create_stat_box(0, 1, "In Queue", lambda: f"{len(queue)}")
    create_stat_box(0, 2, "In Service", lambda: f"{1 if server.is_busy else 0}")
    create_stat_box(0, 3, "Utilization", lambda: f"{env.server_utilization():.1f}%")

    # Row 2: Averages and parameters
    create_stat_box(1, 0, "Avg Queue Length", lambda: f"{queue.length.mean():.2f}")
    create_stat_box(1, 1, "Avg Wait Time (min)", lambda: f"{env.avg_wait_time():.2f}")
    create_stat_box(1, 2, "λ (arrivals/min)", lambda: f"{LAMBDA:.2f}")
    create_stat_box(1, 3, "μ (service/min)", lambda: f"{MU:.2f}")


# =============================================================================
# MAIN SIMULATION
# =============================================================================

def main():
    """
    Initialize and run the M/M/1 queue animation.
    Per Specification Section 9.1: λ=0.8, μ=1.0, 60 minutes.
    """

    global env, queue

    # Create simulation environment
    env = sim.Environment(trace=False, random_seed=RANDOM_SEED)

    # Add custom attributes for statistics tracking
    env.total_wait_time = 0
    env.customers_served = 0
    env.customers_in_system = 0
    env.service_start_time = 0
    env.total_service_time = 0

    # Helper methods for statistics
    def avg_wait_time():
        if env.customers_served > 0:
            return env.total_wait_time / env.customers_served
        return 0.0

    def server_utilization():
        if env.now() > 0:
            # Utilization = (customers served × avg service time) / elapsed time
            # Approximation: ρ = λ/μ
            rho = LAMBDA / MU
            return min(rho * 100, 100)
        return 0.0

    env.avg_wait_time = avg_wait_time
    env.server_utilization = server_utilization

    # Create queue
    queue = sim.Queue("CustomerQueue")

    # Setup animation (Per Spec Section 7)
    env.animation_parameters(
        width=CANVAS_WIDTH,
        height=CANVAS_HEIGHT,
        x0=0,
        y0=0,
        x1=CANVAS_WIDTH,
        y1=CANVAS_HEIGHT,
        speed=ANIMATION_SPEED,
        synced=True,
    )

    setup_animation(env)

    # Create server
    server = Server()

    # Create customer generator
    generator = CustomerGenerator()

    # Monitor for tracking customers in system
    class SystemMonitor(sim.Component):
        def process(self):
            while True:
                env.customers_in_system = Customer.customer_count - env.customers_served
                self.hold(0.1)  # Update every 0.1 time units

    SystemMonitor()

    # Run simulation with animation (Per Spec 9.1)
    env.run(till=DURATION)

    # Print final statistics
    print("\n" + "="*60)
    print("M/M/1 QUEUE SIMULATION - FINAL STATISTICS")
    print("="*60)
    print(f"Simulation Duration:     {DURATION} minutes")
    print(f"Arrival Rate (λ):        {LAMBDA} customers/minute")
    print(f"Service Rate (μ):        {MU} customers/minute")
    print(f"Theoretical ρ (λ/μ):     {LAMBDA/MU:.3f}")
    print("-"*60)
    print(f"Total Arrivals:          {Customer.customer_count}")
    print(f"Customers Served:        {env.customers_served}")
    print(f"Remaining in System:     {env.customers_in_system}")
    print(f"Final Queue Length:      {len(queue)}")
    print("-"*60)
    print(f"Avg Queue Length:        {queue.length.mean():.3f}")
    print(f"Max Queue Length:        {queue.length.maximum}")
    print(f"Avg Wait Time:           {env.avg_wait_time():.3f} minutes")
    print("-"*60)
    print(f"Theoretical Avg Queue:   {(LAMBDA/MU)**2 / (1 - LAMBDA/MU):.3f}")
    print(f"Theoretical Avg Wait:    {LAMBDA / (MU * (MU - LAMBDA)):.3f} minutes")
    print("="*60)


if __name__ == "__main__":
    main()
