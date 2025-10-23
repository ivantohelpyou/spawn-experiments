"""
M/M/1 Queue Optimization using scipy.optimize

Implementation following Method 3 (Pure TDD) - driven by tests.
Uses Nelder-Mead algorithm for derivative-free optimization.
"""

import salabim as sim
from scipy.optimize import minimize
import numpy as np


class MM1Simulation:
    """M/M/1 queue simulation using salabim."""

    def __init__(self, lambda_rate, mu_rate, duration, seed):
        """
        Initialize M/M/1 queue simulation.

        Parameters:
        - lambda_rate: Arrival rate (customers/minute)
        - mu_rate: Service rate (customers/minute)
        - duration: Simulation duration (minutes)
        - seed: Random seed for reproducibility
        """
        self.lambda_rate = lambda_rate
        self.mu_rate = mu_rate
        self.duration = duration
        self.seed = seed

    def run(self):
        """
        Run the simulation and collect statistics.

        Returns:
        - dict with metrics: avg_waiting_time, utilization, avg_queue_length, customers_served
        """
        # Set random seed for reproducibility
        np.random.seed(self.seed)

        # Enable yield-based components (not yieldless)
        sim.yieldless(False)

        # Create simulation environment
        env = sim.Environment(trace=False, random_seed=self.seed)

        # Statistics collectors
        waiting_times = []

        class Customer(sim.Component):
            """Customer component."""

            def process(self):
                arrival_time = env.now()

                # Request server
                yield self.request(server)

                # Calculate waiting time
                wait_time = env.now() - arrival_time
                waiting_times.append(wait_time)

                # Service time (exponential distribution)
                service_time = np.random.exponential(1.0 / mu_rate)
                yield self.hold(service_time)

                # Release server
                self.release(server)

        class CustomerGenerator(sim.Component):
            """Generate customers with exponential inter-arrival times."""

            def process(self):
                while True:
                    # Inter-arrival time (exponential distribution)
                    inter_arrival = np.random.exponential(1.0 / lambda_rate)
                    yield self.hold(inter_arrival)

                    # Create new customer
                    Customer(env=env)

        # Unpack parameters
        lambda_rate = self.lambda_rate
        mu_rate = self.mu_rate

        # Create server resource
        server = sim.Resource(name='server', capacity=1, env=env)

        # Start customer generator
        CustomerGenerator(env=env)

        # Run simulation
        env.run(duration=self.duration)

        # Calculate metrics
        if len(waiting_times) > 0:
            avg_waiting_time = np.mean(waiting_times)
        else:
            avg_waiting_time = 0.0

        # Calculate utilization
        customers_served = len(waiting_times)
        if customers_served > 0:
            # Utilization = lambda / mu (theoretical)
            utilization = self.lambda_rate / self.mu_rate
        else:
            utilization = 0.0

        # Average queue length (use Little's Law: L = lambda * W)
        avg_queue_length = self.lambda_rate * avg_waiting_time

        return {
            'avg_waiting_time': avg_waiting_time,
            'utilization': utilization,
            'avg_queue_length': avg_queue_length,
            'customers_served': customers_served
        }


def objective_function(mu, lambda_rate, duration, seed):
    """
    Objective function for optimization.

    Minimizes average waiting time subject to utilization constraint.

    Parameters:
    - mu: Service rate (optimization variable)
    - lambda_rate: Arrival rate (fixed)
    - duration: Simulation duration (fixed)
    - seed: Random seed (fixed)

    Returns:
    - cost: Average waiting time OR large penalty if infeasible
    """
    # Calculate utilization
    rho = lambda_rate / mu

    # Constraint: 0.70 <= rho <= 0.85 (with small tolerance for boundaries)
    TOLERANCE = 1e-6
    if rho < (0.70 - TOLERANCE) or rho > (0.85 + TOLERANCE):
        # Infeasible: return large penalty
        return 1000.0

    # Feasible: run simulation and return actual waiting time
    sim_obj = MM1Simulation(
        lambda_rate=lambda_rate,
        mu_rate=mu,
        duration=duration,
        seed=seed
    )
    results = sim_obj.run()

    return results['avg_waiting_time']


def optimize_service_rate(lambda_rate, initial_mu, bounds, duration, seed):
    """
    Optimize service rate using scipy.optimize.minimize (Nelder-Mead).

    Parameters:
    - lambda_rate: Arrival rate (customers/minute)
    - initial_mu: Initial guess for service rate
    - bounds: Tuple (min_mu, max_mu) for search space
    - duration: Simulation duration (minutes)
    - seed: Random seed for reproducibility

    Returns:
    - dict with optimization results
    """
    # Run optimization with tighter tolerances for efficiency
    result = minimize(
        fun=objective_function,
        x0=[initial_mu],
        args=(lambda_rate, duration, seed),
        method='Nelder-Mead',
        bounds=[bounds],
        options={'maxiter': 20, 'xatol': 0.02, 'fatol': 0.1}
    )

    # Extract optimal solution
    optimal_mu = result.x[0]

    # Run final simulation with optimal parameters
    final_sim = MM1Simulation(
        lambda_rate=lambda_rate,
        mu_rate=optimal_mu,
        duration=duration,
        seed=seed
    )
    final_results = final_sim.run()

    # Compile results
    return {
        'optimal_mu': optimal_mu,
        'rho': lambda_rate / optimal_mu,
        'avg_waiting_time': final_results['avg_waiting_time'],
        'avg_queue_length': final_results['avg_queue_length'],
        'success': result.success,
        'num_evaluations': result.nfev,
        'num_iterations': result.nit,
        'message': result.message
    }


def main():
    """Main execution function."""
    print("=== scipy.optimize Optimization Results ===")
    print("Algorithm: Nelder-Mead (derivative-free)")
    print("Fixed Parameters: lambda=0.8, Duration=480 min, Seed=42")
    print("Initial Guess: mu_0 = 1.10")
    print("Bounds: [0.85, 1.50]")
    print("Target Utilization: 0.70 <= rho <= 0.85")
    print()

    # Run optimization
    result = optimize_service_rate(
        lambda_rate=0.8,
        initial_mu=1.10,
        bounds=(0.85, 1.50),
        duration=480,
        seed=42
    )

    # Display results
    print("--- Final Result ---")
    print(f"Optimal Service Rate (mu): {result['optimal_mu']:.3f} customers/minute")
    print(f"Server Utilization (rho): {result['rho']:.3f} ({result['rho']*100:.1f}%)")
    print(f"Average Waiting Time: {result['avg_waiting_time']:.3f} minutes")
    print(f"Average Queue Length: {result['avg_queue_length']:.3f} customers")
    print()

    print("--- Convergence Statistics ---")
    print(f"Function Evaluations: {result['num_evaluations']} (vs 21 in grid search)")
    print(f"Iterations: {result['num_iterations']}")
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")

    if result['num_evaluations'] < 21:
        efficiency = ((21 - result['num_evaluations']) / 21) * 100
        print(f"Efficiency Gain: {efficiency:.1f}% fewer simulations")
    print()

    print("--- Validation vs 1.702 Grid Search ---")
    print("Grid Search Optimal mu: 1.10")
    print(f"scipy.optimize Optimal mu: {result['optimal_mu']:.3f}")

    diff_pct = abs(result['optimal_mu'] - 1.10) / 1.10 * 100
    print(f"Difference: {diff_pct:.1f}%")

    if abs(result['optimal_mu'] - 1.10) < 0.05:
        print("Match: Excellent match")
    elif abs(result['optimal_mu'] - 1.10) < 0.10:
        print("Match: Good match")
    else:
        print("Match: Different solution")


if __name__ == '__main__':
    main()
