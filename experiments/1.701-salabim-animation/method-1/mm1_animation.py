"""
Animated M/M/1 Queue Simulation using salabim
Experiment 1.701 - Method 1 (Immediate Implementation)
"""

import salabim as sim


class Customer(sim.Component):
    """Customer arriving to the M/M/1 queue"""

    def setup(self, arrival_num):
        self.arrival_num = arrival_num
        self.arrival_time = env.now()

        # Create visual representation
        self.ao = sim.AnimateRectangle(
            spec=(0, 0, 30, 30),
            fillcolor='blue',
            linewidth=0,
            visible=lambda: self in queue or self == current_customer
        )

    def process(self):
        # Customer arrives
        self.enter(queue)
        stats['total_arrivals'] += 1

        # Wait for server
        if server.ispassive():
            server.activate()

        # Wait to be served
        yield self.passivate()

        # Record waiting time
        wait_time = env.now() - self.arrival_time
        stats['total_wait_time'] += wait_time


class Server(sim.Component):
    """Server processing customers"""

    def process(self):
        global current_customer

        while True:
            if len(queue) == 0:
                current_customer = None
                yield self.passivate()

            # Get next customer
            customer = queue.pop()
            current_customer = customer
            stats['total_served'] += 1

            # Service time (exponential with rate mu)
            service_time = sim.Exponential(rate=mu).sample()

            # Hold for service
            yield self.hold(service_time)

            # Customer leaves
            current_customer = None
            customer.activate()


class CustomerGenerator(sim.Component):
    """Generates customers according to arrival rate lambda"""

    def process(self):
        arrival_count = 0
        while True:
            # Inter-arrival time (exponential with rate lambda)
            inter_arrival = sim.Exponential(rate=lambda_rate).sample()
            yield self.hold(inter_arrival)

            # Create new customer
            arrival_count += 1
            customer = Customer(arrival_num=arrival_count)


# Simulation parameters
lambda_rate = 0.8  # Arrival rate (customers per minute)
mu = 1.0           # Service rate (customers per minute)
duration = 60      # Simulation duration (minutes)

# Statistics tracking
stats = {
    'total_arrivals': 0,
    'total_served': 0,
    'total_wait_time': 0.0
}

# Create environment with animation
env = sim.Environment(trace=False, yieldless=False)

# Global variable to track customer being served
current_customer = None

# Create queue
queue = sim.Queue('waiting_queue')

# Create server
server = Server(name='server')

# Create customer generator
generator = CustomerGenerator()

# Setup animation
env.animation_parameters(
    animate=True,
    video='',
    width=1200,
    height=700,
    background_color='white',
    x0=0,
    y0=0,
    speed=4  # Animation speed multiplier
)

# Title
sim.AnimateText(
    text='M/M/1 Queue Animation',
    x=600,
    y=650,
    fontsize=30,
    anchor='center',
    text_anchor='center',
    textcolor='black'
)

# Subtitle with parameters
sim.AnimateText(
    text=f'Arrival Rate: {lambda_rate} | Service Rate: {mu} | Utilization: {lambda_rate/mu:.2f}',
    x=600,
    y=610,
    fontsize=16,
    anchor='center',
    text_anchor='center',
    textcolor='gray'
)

# Animate queue
sim.AnimateQueue(
    queue=queue,
    x=150,
    y=350,
    direction='e',
    title='Waiting Queue',
    titlecolor='black',
    titlefontsize=18,
    max_length=15
)

# Server area
sim.AnimateRectangle(
    spec=(700, 300, 900, 400),
    fillcolor='lightgray',
    linecolor='black',
    linewidth=2
)

sim.AnimateText(
    text='SERVER',
    x=800,
    y=420,
    fontsize=16,
    anchor='center',
    text_anchor='center',
    textcolor='black'
)

# Server status indicator
sim.AnimateRectangle(
    spec=lambda: (750, 320, 850, 380),
    fillcolor=lambda: 'green' if current_customer is not None else 'red',
    linecolor='black',
    linewidth=2
)

sim.AnimateText(
    text=lambda: 'BUSY' if current_customer is not None else 'IDLE',
    x=800,
    y=350,
    fontsize=14,
    anchor='center',
    text_anchor='center',
    textcolor='white'
)

# Live statistics
sim.AnimateText(
    text='STATISTICS',
    x=100,
    y=550,
    fontsize=20,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Simulation Time: {env.now():.1f} min',
    x=100,
    y=500,
    fontsize=16,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Total Arrivals: {stats["total_arrivals"]}',
    x=100,
    y=470,
    fontsize=16,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Queue Length: {len(queue)}',
    x=100,
    y=440,
    fontsize=16,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Customers Served: {stats["total_served"]}',
    x=100,
    y=410,
    fontsize=16,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Avg Wait Time: {stats["total_wait_time"]/stats["total_served"]:.2f} min' if stats['total_served'] > 0 else 'Avg Wait Time: N/A',
    x=100,
    y=380,
    fontsize=16,
    textcolor='black'
)

sim.AnimateText(
    text=lambda: f'Server Utilization: {(stats["total_served"] / env.now() * (1/mu)):.2%}' if env.now() > 0 else 'Server Utilization: 0%',
    x=100,
    y=350,
    fontsize=16,
    textcolor='black'
)

# Additional visual elements
sim.AnimateText(
    text='ARRIVALS >>',
    x=50,
    y=350,
    fontsize=14,
    textcolor='blue'
)

sim.AnimateText(
    text='>> EXIT',
    x=950,
    y=350,
    fontsize=14,
    textcolor='green'
)

# Run simulation
env.run(duration)

# Print final statistics
print("\n" + "="*50)
print("M/M/1 Queue Simulation Results")
print("="*50)
print(f"\nSimulation Parameters:")
print(f"  Duration: {duration} minutes")
print(f"  Arrival Rate (lambda): {lambda_rate} customers/min")
print(f"  Service Rate (mu): {mu} customers/min")
print(f"  Theoretical Utilization (rho): {lambda_rate/mu:.2%}")
print(f"\nSimulation Results:")
print(f"  Total Arrivals: {stats['total_arrivals']}")
print(f"  Total Served: {stats['total_served']}")
print(f"  Average Wait Time: {stats['total_wait_time']/stats['total_served']:.2f} min" if stats['total_served'] > 0 else "  Average Wait Time: N/A")
print(f"  Observed Utilization: {(stats['total_served'] / duration * (1/mu)):.2%}")
print(f"\nQueue Statistics:")
print(f"  Mean Queue Length: {queue.length.mean():.2f}")
print(f"  Max Queue Length: {queue.length.max():.0f}")
print(f"  Mean Waiting Time: {queue.length_of_stay.mean():.2f} min")
print("="*50)
