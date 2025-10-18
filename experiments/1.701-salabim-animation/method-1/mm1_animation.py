"""
Animated M/M/1 Queue Simulation using salabim
Experiment 1.701 - Method 1 (Immediate Implementation)

This simulation creates an animated visualization of an M/M/1 queue system
with real-time statistics and visual representation of customers in queue and being served.

NOTE: For headless environments (WSL), this creates a text-based live animation
and also collects data for post-simulation visualization.
"""

import salabim as sim
import time
import os


class Customer(sim.Component):
    """Customer arriving to the M/M/1 queue system"""

    def setup(self, arrival_num):
        self.arrival_num = arrival_num
        self.arrival_time = env.now()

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


class AnimationDisplay(sim.Component):
    """Component that displays live text-based animation"""

    def process(self):
        while True:
            # Update display every 0.5 simulation time units
            yield self.hold(0.5)

            # Clear screen (works on most terminals)
            os.system('clear' if os.name != 'nt' else 'cls')

            # Display header
            print("=" * 80)
            print("M/M/1 QUEUE LIVE ANIMATION".center(80))
            print("=" * 80)
            print()

            # Display parameters
            print(f"Arrival Rate (λ): {lambda_rate}/min  |  Service Rate (μ): {mu}/min  |  Utilization (ρ): {lambda_rate/mu:.1%}")
            print()

            # Display current time
            print(f"Simulation Time: {env.now():.2f} / {duration} minutes")
            print()

            # Visual representation of queue
            queue_vis = self._visualize_queue()
            server_vis = self._visualize_server()

            print("┌" + "─" * 78 + "┐")
            print("│" + " ARRIVALS → ".ljust(78) + "│")
            print("│" + " " * 78 + "│")
            print("│" + queue_vis.ljust(78) + "│")
            print("│" + " " * 78 + "│")
            print("│" + server_vis.ljust(78) + "│")
            print("│" + " " * 78 + "│")
            print("│" + " → EXIT ".ljust(78) + "│")
            print("└" + "─" * 78 + "┘")
            print()

            # Display statistics
            self._display_stats()

    def _visualize_queue(self):
        """Create text visualization of queue"""
        queue_length = len(queue)
        if queue_length == 0:
            return " Queue: [empty]"
        else:
            # Show up to 15 customers
            customers_to_show = min(queue_length, 15)
            queue_str = " Queue: [" + "█" * customers_to_show
            if queue_length > 15:
                queue_str += f"...+{queue_length - 15}]"
            else:
                queue_str += "]"
            queue_str += f"  ({queue_length} waiting)"
            return queue_str

    def _visualize_server(self):
        """Create text visualization of server"""
        if current_customer is not None:
            return " Server: [BUSY ●] Processing customer"
        else:
            return " Server: [IDLE ○] Waiting for customers"

    def _display_stats(self):
        """Display current statistics"""
        print("STATISTICS:")
        print("─" * 80)
        print(f"  Total Arrivals:      {stats['total_arrivals']:5d}")
        print(f"  Customers Served:    {stats['total_served']:5d}")
        print(f"  Current Queue Length:{len(queue):5d}")

        if stats['total_served'] > 0:
            avg_wait = stats['total_wait_time'] / stats['total_served']
            print(f"  Avg Wait Time:       {avg_wait:5.2f} min")
        else:
            print(f"  Avg Wait Time:           -- min")

        if env.now() > 1:
            observed_util = (stats['total_served'] / env.now() * (1/mu))
            print(f"  Observed Utilization:{observed_util:5.1%}")
        else:
            print(f"  Observed Utilization:    --")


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

# Create animation display component
display = AnimationDisplay()

# =============================================================================
# RUN SIMULATION
# =============================================================================

print("\n" + "="*80)
print("Starting M/M/1 Queue Animation...".center(80))
print("="*80)
print()
print(f"Parameters: λ={lambda_rate}/min, μ={mu}/min, duration={duration} min")
print()
print("Press Ctrl+C to stop early")
print()
time.sleep(2)  # Give user time to read

try:
    env.run(duration)
except KeyboardInterrupt:
    print("\n\nSimulation interrupted by user")

# Clear screen one more time for final results
os.system('clear' if os.name != 'nt' else 'cls')

# =============================================================================
# FINAL STATISTICS
# =============================================================================

print("\n" + "="*80)
print("M/M/1 QUEUE SIMULATION RESULTS".center(80))
print("="*80)

print(f"\nSimulation Parameters:")
print(f"  Duration:             {duration} minutes")
print(f"  Arrival Rate (λ):     {lambda_rate} customers/min")
print(f"  Service Rate (μ):     {mu} customers/min")
print(f"  Theoretical Util (ρ): {lambda_rate/mu:.2%}")

print(f"\nObserved Results:")
print(f"  Total Arrivals:       {stats['total_arrivals']}")
print(f"  Customers Served:     {stats['total_served']}")

if stats['total_served'] > 0:
    print(f"  Avg Wait Time:        {stats['total_wait_time']/stats['total_served']:.2f} min")
    print(f"  Observed Utilization: {(stats['total_served'] / duration * (1/mu)):.2%}")
else:
    print(f"  Avg Wait Time:        N/A")
    print(f"  Observed Utilization: N/A")

print(f"\nQueue Statistics:")
print(f"  Mean Queue Length:    {queue.length.mean():.2f}")
print(f"  Max Queue Length:     {queue.length.maximum():.0f}")
print(f"  Mean Waiting Time:    {queue.length_of_stay.mean():.2f} min")

# Theoretical values for comparison
theoretical_L = lambda_rate**2 / (mu * (mu - lambda_rate))
theoretical_Lq = lambda_rate**2 / (mu * (mu - lambda_rate))
theoretical_W = lambda_rate / (mu * (mu - lambda_rate))
theoretical_Wq = lambda_rate / (mu * (mu - lambda_rate))

print(f"\nTheoretical Values (M/M/1 Formulas):")
print(f"  Expected Queue Length: {theoretical_L:.2f}")
print(f"  Expected Wait Time:    {theoretical_W:.2f} min")

print("\n" + "="*80 + "\n")
