"""
M/M/1 Queue Grid Search Optimizer
Method 3: Pure Test-Driven Development

Implementation follows RED-GREEN-REFACTOR cycle.
"""

import salabim as sim
import pandas as pd
import numpy as np


class MM1Simulation:
    """M/M/1 queue simulation component"""

    def __init__(self, lambda_rate, mu_rate, duration, seed):
        """
        Initialize M/M/1 simulation.

        Args:
            lambda_rate: Arrival rate (customers/minute)
            mu_rate: Service rate (customers/minute)
            duration: Simulation duration (minutes)
            seed: Random seed for reproducibility
        """
        self.lambda_rate = lambda_rate
        self.mu_rate = mu_rate
        self.duration = duration
        self.seed = seed

    def run(self):
        """
        Run the M/M/1 simulation.

        Returns:
            dict: Results with keys 'mu', 'rho', 'Wq', 'Lq'
        """
        # Create simulation environment (disable yieldless mode to allow generators)
        env = sim.Environment(random_seed=self.seed, trace=False, yieldless=False)

        # Create server resource
        server = sim.Resource('server', capacity=1, env=env)

        # Statistics collectors
        waiting_times = []
        service_times = []

        # Store rates for access in nested classes
        lambda_rate = self.lambda_rate
        mu_rate = self.mu_rate

        class Customer(sim.Component):
            def setup(self):
                self.arrival_time = env.now()

            def process(self):
                # Request server
                yield self.request(server)

                # Record waiting time
                wait_time = env.now() - self.arrival_time
                waiting_times.append(wait_time)

                # Service time (exponential distribution)
                service_time = env.Exponential(mean=1/mu_rate).sample()
                service_times.append(service_time)

                # Hold for service
                yield self.hold(service_time)

                # Release server
                self.release(server)

        class CustomerGenerator(sim.Component):
            def process(self):
                while True:
                    # Create new customer
                    Customer()

                    # Wait for next arrival (exponential distribution)
                    interarrival_time = env.Exponential(mean=1/lambda_rate).sample()
                    yield self.hold(interarrival_time)

        # Start customer generator
        CustomerGenerator()

        # Run simulation
        env.run(till=self.duration)

        # Calculate metrics
        if len(waiting_times) > 0:
            avg_wait_time = np.mean(waiting_times)
            avg_queue_length = self.lambda_rate * avg_wait_time  # Little's Law
        else:
            avg_wait_time = 0
            avg_queue_length = 0

        # Calculate server utilization using resource occupancy
        # Occupancy gives fraction of time resource was in use
        utilization = server.occupancy.mean()

        return {
            'mu': self.mu_rate,
            'rho': utilization,
            'Wq': avg_wait_time,
            'Lq': avg_queue_length
        }


def grid_search(lambda_rate, mu_range, duration, seed):
    """
    Perform grid search over service rates.

    Args:
        lambda_rate: Fixed arrival rate
        mu_range: Array of service rates to test
        duration: Simulation duration for each test
        seed: Random seed for reproducibility

    Returns:
        pandas.DataFrame: Results with columns ['mu', 'rho', 'Wq', 'Lq', 'feasible']
    """
    results = []

    for mu in mu_range:
        # Run simulation for this parameter
        sim_obj = MM1Simulation(
            lambda_rate=lambda_rate,
            mu_rate=mu,
            duration=duration,
            seed=seed
        )
        result = sim_obj.run()

        # Check feasibility (0.70 <= rho <= 0.85)
        result['feasible'] = 0.70 <= result['rho'] <= 0.85

        results.append(result)

    # Convert to DataFrame
    df = pd.DataFrame(results)

    return df


def find_optimal(results, rho_min, rho_max):
    """
    Find optimal solution with minimum waiting time.

    Args:
        results: DataFrame from grid_search
        rho_min: Minimum acceptable utilization
        rho_max: Maximum acceptable utilization

    Returns:
        dict: Optimal solution or None if no feasible solutions
    """
    # Filter feasible solutions
    feasible = results[results['feasible'] == True]

    if len(feasible) == 0:
        return None

    # Find minimum waiting time
    optimal_idx = feasible['Wq'].idxmin()
    optimal_row = results.loc[optimal_idx]

    return {
        'mu': optimal_row['mu'],
        'rho': optimal_row['rho'],
        'Wq': optimal_row['Wq'],
        'Lq': optimal_row['Lq']
    }


def calculate_theoretical_metrics(lambda_rate, mu_rate):
    """
    Calculate theoretical M/M/1 metrics.

    Args:
        lambda_rate: Arrival rate
        mu_rate: Service rate

    Returns:
        dict: Theoretical metrics
    """
    rho = lambda_rate / mu_rate

    if mu_rate <= lambda_rate:
        # Unstable queue
        return {
            'rho': rho,
            'Wq': float('inf'),
            'Lq': float('inf')
        }

    # M/M/1 formulas
    Wq = rho / (mu_rate - lambda_rate)
    Lq = lambda_rate * Wq

    return {
        'rho': rho,
        'Wq': Wq,
        'Lq': Lq
    }


def main():
    """Main execution function"""
    print("=== Grid Search Optimization Results ===")
    print("Search Space: mu in [0.85, 1.50], step=0.05 (21 points)")
    print("Fixed Parameters: lambda=0.8, Duration=480 min, Seed=42")
    print("Target Utilization: 0.70 <= rho <= 0.85")
    print()

    # Run grid search with 21 evenly spaced points
    mu_range = np.linspace(0.85, 1.50, 21)
    results = grid_search(
        lambda_rate=0.8,
        mu_range=mu_range,
        duration=480,
        seed=42
    )

    # Display results table
    print("--- Results Table ---")
    print(results.to_string(index=False))
    print()

    # Find optimal
    optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

    if optimal:
        print("--- Optimal Solution ---")
        print(f"Best Service Rate (mu): {optimal['mu']:.2f} customers/minute")
        print(f"Server Utilization (rho): {optimal['rho']:.3f} ({optimal['rho']*100:.1f}%)")
        print(f"Average Waiting Time: {optimal['Wq']:.2f} minutes")
        print(f"Average Queue Length: {optimal['Lq']:.2f} customers")
        print()

        # Comparison
        feasible_count = results['feasible'].sum()
        print("--- Comparison ---")
        print(f"All Tested Configurations: {len(results)}")
        print(f"Feasible Configurations: {feasible_count}")

        if feasible_count > 1:
            feasible_results = results[results['feasible']]
            worst_wq = feasible_results['Wq'].max()
            improvement = ((worst_wq - optimal['Wq']) / worst_wq) * 100
            print(f"Best vs Worst (feasible): {improvement:.1f}% wait time improvement")
    else:
        print("No feasible solutions found!")


if __name__ == "__main__":
    main()
