#!/usr/bin/env python3
"""
M/M/1 Queue Simulation using salabim
METHOD 1: Immediate Implementation

An M/M/1 queue is a single-server queueing system with:
- M: Markovian (exponential) arrival process
- M: Markovian (exponential) service process
- 1: Single server

This simulation collects key performance metrics including:
- Average waiting time
- Average queue length
- Server utilization
- Maximum queue length observed
"""

import salabim as sim
import random
import argparse


class Customer(sim.Component):
    """
    Customer component that arrives, waits in queue, gets served, and departs.

    Process:
    1. Arrive at system (time recorded)
    2. Request server (wait in queue if busy)
    3. Get served (exponential service time)
    4. Depart from system
    """

    def process(self):
        # Record arrival time
        arrival_time = self.env.now()

        # Request the server (will wait if busy)
        yield self.request(server)

        # Calculate waiting time (time in queue)
        wait_time = self.env.now() - arrival_time
        wait_times.append(wait_time)

        # Service time (exponential distribution)
        service_time = random.expovariate(mu)
        yield self.hold(service_time)

        # Release server
        self.release(server)

        # Track completed customers
        customers_served.append(1)


class CustomerGenerator(sim.Component):
    """
    Generator component that creates customers at random intervals.

    Generates customers with exponential inter-arrival times according
    to the specified arrival rate (lambda).
    """

    def process(self):
        while True:
            # Generate a new customer
            Customer()
            customers_arrived.append(1)

            # Wait for next arrival (exponential inter-arrival time)
            inter_arrival = random.expovariate(lambda_rate)
            yield self.hold(inter_arrival)


def run_simulation(lambda_rate=0.8, mu=1.0, sim_duration=480, random_seed=42):
    """
    Run the M/M/1 queue simulation with specified parameters.

    Args:
        lambda_rate: Arrival rate (customers per minute)
        mu: Service rate (customers per minute)
        sim_duration: Simulation duration (minutes)
        random_seed: Random seed for reproducibility

    Returns:
        Dictionary containing simulation results
    """
    global server, wait_times, customers_arrived, customers_served

    # Make parameters available to component classes
    globals()['lambda_rate'] = lambda_rate
    globals()['mu'] = mu

    # Check stability condition
    rho = lambda_rate / mu
    if rho >= 1.0:
        print(f"WARNING: System is unstable! rho = {rho:.2f} >= 1.0")
        print(f"Queue will grow without bound.\n")

    # Initialize statistics collection
    wait_times = []
    customers_arrived = []
    customers_served = []

    # Initialize environment
    sim.yieldless(False)
    env = sim.Environment(trace=False, random_seed=random_seed)

    # Create server resource
    server = sim.Resource('Server', capacity=1)

    # Start customer generator
    CustomerGenerator()

    # Display simulation parameters
    print(f"M/M/1 Queue Simulation")
    print(f"=" * 50)
    print(f"Lambda (arrival rate): {lambda_rate} customers/min")
    print(f"Mu (service rate): {mu} customers/min")
    print(f"Rho (utilization): {rho:.3f}")
    print(f"Simulation duration: {sim_duration} minutes")
    print(f"Random seed: {random_seed}")
    print(f"\nRunning simulation...")

    # Run simulation
    env.run(till=sim_duration)

    # Collect statistics
    total_arrived = len(customers_arrived)
    total_served = len(customers_served)
    avg_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0
    server_utilization = server.occupancy.mean()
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

    # Return results as dictionary
    return {
        'total_arrived': total_arrived,
        'total_served': total_served,
        'avg_wait_time': avg_wait_time,
        'avg_queue_length': avg_queue_length,
        'max_queue_length': max_queue_length,
        'server_utilization': server_utilization,
        'rho': rho
    }


if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='M/M/1 Queue Simulation')
    parser.add_argument('--lambda-rate', type=float, default=0.8,
                        help='Arrival rate (customers/min), default=0.8')
    parser.add_argument('--mu', type=float, default=1.0,
                        help='Service rate (customers/min), default=1.0')
    parser.add_argument('--duration', type=float, default=480,
                        help='Simulation duration (minutes), default=480')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed, default=42')

    args = parser.parse_args()

    # Run simulation with parsed arguments
    results = run_simulation(
        lambda_rate=args.lambda_rate,
        mu=args.mu,
        sim_duration=args.duration,
        random_seed=args.seed
    )
