"""
Animated M/M/1 Queue Simulation using salabim
Experiment 1.701 - Method 1 (Immediate Implementation)

This simulation creates an animated visualization of an M/M/1 queue system
with real-time statistics and visual representation of customers in queue and being served.
"""

import salabim as sim


class Customer(sim.Component):
    """Customer arriving to the M/M/1 queue system"""

    def setup(self, arrival_num):
        self.arrival_num = arrival_num
        self.arrival_time = env.now()

        # Create visual representation - blue rectangle for customer
        self.ao = sim.AnimateRectangle(
            spec=(0, 0, 30, 30),
            fillcolor='dodgerblue',
            linewidth=1,
            linecolor='darkblue',
            visible=lambda: self in queue or self == current_customer
        )

    def process(self):
        # Customer arrives and enters queue
        self.enter(queue)
        stats['total_arrivals'] += 1

        # Activate server if idle
        if server.ispassive():
            server.activate()

        # Wait to be served
        yield self.passivate()

        # Record waiting time when service complete
        wait_time = env.now() - self.arrival_time
        stats['total_wait_time'] += wait_time


class Server(sim.Component):
    """Server that processes customers from the queue"""

    def process(self):
        global current_customer

        while True:
            # Wait if queue is empty
            if len(queue) == 0:
                current_customer = None
                yield self.passivate()

            # Get next customer from queue
            customer = queue.pop()
            current_customer = customer
            stats['total_served'] += 1

            # Service time (exponential distribution)
            service_time = sim.Exponential(rate=mu).sample()

            # Process customer
            yield self.hold(service_time)

            # Customer leaves system
            current_customer = None
            customer.activate()


class CustomerGenerator(sim.Component):
    """Generates customer arrivals according to Poisson process"""

    def process(self):
        arrival_count = 0
        while True:
            # Inter-arrival time (exponential distribution)
            inter_arrival = sim.Exponential(rate=lambda_rate).sample()
            yield self.hold(inter_arrival)

            # Create new customer
            arrival_count += 1
            customer = Customer(arrival_num=arrival_count)


# =============================================================================
# SIMULATION PARAMETERS
# =============================================================================

lambda_rate = 0.8  # Arrival rate (customers per minute)
mu = 1.0           # Service rate (customers per minute)
duration = 60      # Simulation duration (minutes)

# Statistics tracking dictionary
stats = {
    'total_arrivals': 0,
    'total_served': 0,
    'total_wait_time': 0.0
}

# =============================================================================
# ENVIRONMENT AND COMPONENTS SETUP
# =============================================================================

# Create simulation environment (yieldless=False for generator-based processes)
env = sim.Environment(trace=False, yieldless=False)

# Global variable to track customer currently being served
current_customer = None

# Create queue for waiting customers
queue = sim.Queue('waiting_queue')

# Create server component
server = Server(name='server')

# Create customer generator
generator = CustomerGenerator()

# =============================================================================
# ANIMATION SETUP
# =============================================================================

# Configure animation parameters - saves to video file for headless WSL
env.animation_parameters(
    animate=True,
    video='mm1_queue_animation.mp4',  # Save to video file
    width=1200,
    height=700,
    background_color='white',
    x0=0,
    y0=0,
    speed=5,  # Animation speed multiplier
    modelname='M/M/1 Queue System'
)

# Main title
sim.AnimateText(
    text='M/M/1 Queue Animation',
    x=600,
    y=650,
    fontsize=30,
    anchor='center',
    text_anchor='center',
    textcolor='navy'
)

# Subtitle with system parameters
sim.AnimateText(
    text=f'Arrival Rate (λ): {lambda_rate}/min | Service Rate (μ): {mu}/min | Theoretical Utilization (ρ): {lambda_rate/mu:.1%}',
    x=600,
    y=610,
    fontsize=14,
    anchor='center',
    text_anchor='center',
    textcolor='gray'
)

# =============================================================================
# VISUAL COMPONENTS - QUEUE
# =============================================================================

# Animate the waiting queue
sim.AnimateQueue(
    queue=queue,
    x=200,
    y=350,
    direction='e',  # East direction (left to right)
    title='Waiting Queue',
    titlecolor='navy',
    titlefontsize=18,
    max_length=15  # Maximum items to display
)

# Arrival indicator
sim.AnimateText(
    text='ARRIVALS →',
    x=80,
    y=350,
    fontsize=14,
    textcolor='dodgerblue',
    anchor='w'
)

# =============================================================================
# VISUAL COMPONENTS - SERVER
# =============================================================================

# Server area background
sim.AnimateRectangle(
    spec=(750, 280, 950, 420),
    fillcolor='lightgray',
    linecolor='black',
    linewidth=2
)

# Server label
sim.AnimateText(
    text='SERVER',
    x=850,
    y=440,
    fontsize=18,
    anchor='center',
    text_anchor='center',
    textcolor='black',
    fontweight='bold'
)

# Server status indicator (green=busy, red=idle)
sim.AnimateRectangle(
    spec=(790, 310, 910, 390),
    fillcolor=lambda: 'limegreen' if current_customer is not None else 'tomato',
    linecolor='black',
    linewidth=3
)

# Server status text
sim.AnimateText(
    text=lambda: 'BUSY' if current_customer is not None else 'IDLE',
    x=850,
    y=350,
    fontsize=16,
    anchor='center',
    text_anchor='center',
    textcolor='white',
    fontweight='bold'
)

# Exit indicator
sim.AnimateText(
    text='→ EXIT',
    x=980,
    y=350,
    fontsize=14,
    textcolor='green',
    anchor='w'
)

# =============================================================================
# VISUAL COMPONENTS - STATISTICS DISPLAY
# =============================================================================

# Statistics box background
sim.AnimateRectangle(
    spec=(50, 320, 350, 570),
    fillcolor='lightyellow',
    linecolor='darkgoldenrod',
    linewidth=2
)

# Statistics header
sim.AnimateText(
    text='LIVE STATISTICS',
    x=200,
    y=540,
    fontsize=20,
    anchor='center',
    text_anchor='center',
    textcolor='darkgoldenrod',
    fontweight='bold'
)

# Simulation time
sim.AnimateText(
    text=lambda: f'Sim Time: {env.now():.1f} min',
    x=70,
    y=500,
    fontsize=15,
    textcolor='black'
)

# Total arrivals
sim.AnimateText(
    text=lambda: f'Arrivals: {stats["total_arrivals"]}',
    x=70,
    y=470,
    fontsize=15,
    textcolor='black'
)

# Current queue length
sim.AnimateText(
    text=lambda: f'Queue Length: {len(queue)}',
    x=70,
    y=440,
    fontsize=15,
    textcolor='black'
)

# Customers served
sim.AnimateText(
    text=lambda: f'Served: {stats["total_served"]}',
    x=70,
    y=410,
    fontsize=15,
    textcolor='black'
)

# Average wait time
sim.AnimateText(
    text=lambda: f'Avg Wait: {stats["total_wait_time"]/stats["total_served"]:.2f} min' if stats['total_served'] > 0 else 'Avg Wait: --',
    x=70,
    y=380,
    fontsize=15,
    textcolor='black'
)

# Server utilization
sim.AnimateText(
    text=lambda: f'Utilization: {(stats["total_served"] / env.now() * (1/mu)):.1%}' if env.now() > 1 else 'Utilization: --',
    x=70,
    y=350,
    fontsize=15,
    textcolor='black'
)

# =============================================================================
# RUN SIMULATION
# =============================================================================

print("Starting M/M/1 Queue Animation...")
print(f"Generating animation video: mm1_queue_animation.mp4")
print(f"Duration: {duration} minutes")
print(f"This may take a moment...\n")

env.run(duration)

# =============================================================================
# FINAL STATISTICS
# =============================================================================

print("\n" + "="*60)
print("M/M/1 QUEUE SIMULATION RESULTS")
print("="*60)

print(f"\nSimulation Parameters:")
print(f"  Duration:            {duration} minutes")
print(f"  Arrival Rate (λ):    {lambda_rate} customers/min")
print(f"  Service Rate (μ):    {mu} customers/min")
print(f"  Theoretical Util (ρ): {lambda_rate/mu:.2%}")

print(f"\nObserved Results:")
print(f"  Total Arrivals:      {stats['total_arrivals']}")
print(f"  Customers Served:    {stats['total_served']}")
if stats['total_served'] > 0:
    print(f"  Avg Wait Time:       {stats['total_wait_time']/stats['total_served']:.2f} min")
    print(f"  Observed Utilization: {(stats['total_served'] / duration * (1/mu)):.2%}")

print(f"\nQueue Statistics:")
print(f"  Mean Queue Length:   {queue.length.mean():.2f}")
print(f"  Max Queue Length:    {queue.length.max():.0f}")
print(f"  Mean Waiting Time:   {queue.length_of_stay.mean():.2f} min")

print("\n" + "="*60)
print("Animation video saved to: mm1_queue_animation.mp4")
print("="*60 + "\n")
