#!/usr/bin/env python3
"""
M/M/1 Queue Simulation using salabim
METHOD 1: Immediate Implementation
"""

import salabim as sim
import random


class Customer(sim.Component):
    """Customer arriving to the queue"""

    def process(self):
        # Record arrival time
        arrival_time = self.env.now()

        # Request the server
        yield self.request(server)

        # Calculate waiting time
        wait_time = self.env.now() - arrival_time
        wait_times.append(wait_time)

        # Service time (exponential)
        service_time = random.expovariate(mu)
        yield self.hold(service_time)

        # Release server
        self.release(server)

        # Track completed customers
        customers_served.append(1)


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times"""

    def process(self):
        while True:
            # Generate customer
            Customer()
            customers_arrived.append(1)

            # Wait for next arrival (exponential)
            inter_arrival = random.expovariate(lambda_rate)
            yield self.hold(inter_arrival)


# Simulation parameters
lambda_rate = 0.8  # arrivals per minute
mu = 1.0           # service rate per minute
sim_duration = 480  # minutes (8 hours)
random_seed = 42

# Check stability
rho = lambda_rate / mu
if rho >= 1.0:
    print(f"WARNING: System is unstable! rho = {rho:.2f} >= 1.0")
    print(f"Queue will grow without bound.\n")

# Statistics collection
wait_times = []
customers_arrived = []
customers_served = []
queue_lengths = []

# Initialize environment
sim.yieldless(False)
env = sim.Environment(trace=False, random_seed=random_seed)

# Create server resource
server = sim.Resource('Server', capacity=1)

# Start customer generator
CustomerGenerator()

# Run simulation
print(f"M/M/1 Queue Simulation")
print(f"=" * 50)
print(f"Lambda (arrival rate): {lambda_rate} customers/min")
print(f"Mu (service rate): {mu} customers/min")
print(f"Rho (utilization): {rho:.3f}")
print(f"Simulation duration: {sim_duration} minutes")
print(f"Random seed: {random_seed}")
print(f"\nRunning simulation...")

env.run(till=sim_duration)

# Collect final statistics
total_arrived = len(customers_arrived)
total_served = len(customers_served)
avg_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0
server_utilization = server.occupancy.mean()

# Calculate average queue length using monitor
avg_queue_length = server.requesters().length.mean()
max_queue_length = server.requesters().length.maximum()

# Display results
print(f"\nSimulation Results")
print(f"=" * 50)
print(f"Total customers arrived: {total_arrived}")
print(f"Total customers served: {total_served}")
print(f"Average waiting time: {avg_wait_time:.2f} minutes")
print(f"Average queue length: {avg_queue_length:.2f} customers")
print(f"Maximum queue length: {max_queue_length:.0f} customers")
print(f"Server utilization: {server_utilization:.3f} ({server_utilization*100:.1f}%)")
print(f"=" * 50)
