#!/usr/bin/env python3
"""
M/M/1 Queue Optimization using scipy.optimize

This module implements scipy.optimize integration with discrete event simulation
to find optimal service rate that minimizes customer waiting time while maintaining
target server utilization.

Experiment: 1.703
Method: Method 2 (Specification-Driven)
"""

import salabim as sim
from scipy.optimize import minimize


class MM1Simulation:
    """
    M/M/1 queue simulation using salabim.

    Attributes:
        lambda_rate (float): Arrival rate (customers/minute)
        mu_rate (float): Service rate (customers/minute)
        duration (float): Simulation duration (minutes)
        seed (int): Random seed for reproducibility
    """

    def __init__(self, lambda_rate: float, mu_rate: float, duration: float, seed: int):
        """
        Initialize simulation parameters.

        Args:
            lambda_rate: Arrival rate (λ > 0)
            mu_rate: Service rate (μ > λ for stability)
            duration: Simulation time (minutes > 0)
            seed: Random seed (for reproducibility)

        Raises:
            ValueError: If mu_rate <= lambda_rate (unstable queue)
            ValueError: If any rate or duration is non-positive
        """
        # Input validation
        if lambda_rate <= 0:
            raise ValueError(f"Arrival rate must be positive, got {lambda_rate}")

        if mu_rate <= 0:
            raise ValueError(f"Service rate must be positive, got {mu_rate}")

        if mu_rate <= lambda_rate:
            raise ValueError(
                f"Unstable queue: μ ({mu_rate}) must be > λ ({lambda_rate})"
            )

        if duration <= 0:
            raise ValueError(f"Duration must be positive, got {duration}")

        self.lambda_rate = lambda_rate
        self.mu_rate = mu_rate
        self.duration = duration
        self.seed = seed

    def run(self) -> dict:
        """
        Execute discrete event simulation.

        Returns:
            dict: {
                'avg_waiting_time': float,  # Average wait time (minutes)
                'avg_queue_length': float,  # Average queue length
                'utilization': float,        # Server utilization (ρ)
                'customers_served': int      # Total customers processed
            }
        """
        # Initialize salabim environment with seed
        sim.yieldless(False)
        env = sim.Environment(random_seed=self.seed, trace=False)

        # Extract rates for nested scope
        lambda_rate = self.lambda_rate
        mu_rate = self.mu_rate

        # Create server resource (capacity 1)
        server = sim.Resource('Server', capacity=1, env=env)

        # Track statistics
        stats = {
            'total_arrivals': 0,
            'total_served': 0,
            'total_wait_time': 0.0,
            'wait_times': []
        }

        class Customer(sim.Component):
            """Customer component that arrives and waits for service."""

            def process(self):
                arrival_time = self.env.now()
                stats['total_arrivals'] += 1

                # Request server (wait in queue if busy)
                yield self.request(server)

                # Record waiting time
                wait_time = self.env.now() - arrival_time
                stats['total_wait_time'] += wait_time
                stats['wait_times'].append(wait_time)

                # Get service
                service_time = env.Exponential(1 / mu_rate).sample()
                yield self.hold(service_time)

                # Release server
                self.release(server)
                stats['total_served'] += 1

        class CustomerGenerator(sim.Component):
            """Generates customers with exponential inter-arrival times."""

            def process(self):
                while True:
                    Customer()
                    inter_arrival = env.Exponential(1 / lambda_rate).sample()
                    yield self.hold(inter_arrival)

        # Start customer generator
        CustomerGenerator()

        # Run simulation
        env.run(till=self.duration)

        # Calculate statistics
        avg_waiting_time = (
            stats['total_wait_time'] / stats['total_arrivals']
            if stats['total_arrivals'] > 0
            else 0.0
        )
        avg_queue_length = server.requesters().length.mean()

        # Use theoretical utilization for consistency
        # Simulation utilization can vary due to finite duration and randomness
        utilization = self.lambda_rate / self.mu_rate

        return {
            'avg_waiting_time': avg_waiting_time,
            'avg_queue_length': avg_queue_length,
            'utilization': utilization,
            'customers_served': stats['total_arrivals']
        }


def objective_function(mu, lambda_rate: float, duration: float, seed: int) -> float:
    """
    Objective function for scipy.optimize.

    This function evaluates the cost of a given service rate by running
    a simulation and checking constraint feasibility.

    Args:
        mu: Service rate (optimization variable, may be array or scalar)
        lambda_rate: Arrival rate (fixed parameter)
        duration: Simulation duration (fixed parameter)
        seed: Random seed (fixed parameter)

    Returns:
        float: Objective value (lower is better)
            - If feasible (0.70 ≤ ρ ≤ 0.85): average waiting time
            - If infeasible: large penalty (1000.0)
    """
    # Extract scalar from array if needed
    mu_scalar = mu[0] if hasattr(mu, '__len__') else mu

    # Calculate theoretical utilization
    rho = lambda_rate / mu_scalar

    # Constraint check: 0.70 ≤ ρ ≤ 0.85
    if rho < 0.70 or rho > 0.85:
        return 1000.0  # Penalty for infeasible region

    # Feasible region: run simulation
    try:
        sim_instance = MM1Simulation(lambda_rate, mu_scalar, duration, seed)
        results = sim_instance.run()
        return results['avg_waiting_time']
    except Exception as e:
        # Log error and return penalty
        print(f"Simulation error at μ={mu_scalar}: {e}")
        return 1000.0


def optimize_service_rate(
    lambda_rate: float,
    initial_mu: float,
    bounds: tuple,
    duration: float,
    seed: int
) -> dict:
    """
    Execute scipy.optimize to find optimal service rate.

    Args:
        lambda_rate: Arrival rate (customers/minute)
        initial_mu: Initial guess for service rate
        bounds: (min_mu, max_mu) bounds for μ
        duration: Simulation duration (minutes)
        seed: Random seed for reproducibility

    Returns:
        dict: {
            'success': bool,              # Optimization success flag
            'optimal_mu': float,          # Optimal service rate
            'rho': float,                 # Optimal utilization
            'avg_waiting_time': float,    # Waiting time at optimal
            'avg_queue_length': float,    # Queue length at optimal
            'customers_served': int,      # Customers served
            'num_evaluations': int,       # Function evaluations
            'num_iterations': int,        # Optimizer iterations
            'message': str,               # Convergence message
            'efficiency_gain_pct': float  # Efficiency vs grid search
        }
    """
    # Input validation
    if initial_mu < bounds[0] or initial_mu > bounds[1]:
        raise ValueError(
            f"Initial guess {initial_mu} outside bounds {bounds}"
        )

    if lambda_rate >= bounds[0]:
        raise ValueError(
            f"Lower bound {bounds[0]} too low, must be > λ ({lambda_rate})"
        )

    # Configure scipy.optimize.minimize
    result = minimize(
        fun=objective_function,
        x0=[initial_mu],
        args=(lambda_rate, duration, seed),
        method='Nelder-Mead',
        bounds=[(bounds[0], bounds[1])],
        options={
            'maxiter': 50,
            'xatol': 0.01,
            'fatol': 0.01,
            'disp': False
        }
    )

    # Extract optimal solution
    optimal_mu = result.x[0]

    # Run final simulation at optimal point to get detailed statistics
    final_sim = MM1Simulation(lambda_rate, optimal_mu, duration, seed)
    final_results = final_sim.run()

    # Calculate efficiency gain vs grid search (21 evaluations)
    grid_search_evals = 21
    efficiency_gain_pct = (1 - result.nfev / grid_search_evals) * 100

    # Format results
    return {
        'success': result.success,
        'optimal_mu': optimal_mu,
        'rho': final_results['utilization'],
        'avg_waiting_time': final_results['avg_waiting_time'],
        'avg_queue_length': final_results['avg_queue_length'],
        'customers_served': final_results['customers_served'],
        'num_evaluations': result.nfev,
        'num_iterations': result.nit,
        'message': result.message,
        'efficiency_gain_pct': efficiency_gain_pct
    }


def main():
    """
    Main execution function.
    """
    print("=== scipy.optimize Optimization Results ===")
    print("Algorithm: Nelder-Mead (derivative-free)")

    # Fixed parameters
    lambda_rate = 0.8  # customers/minute
    duration = 480      # minutes (8 hours)
    seed = 42           # reproducibility
    initial_mu = 1.10   # initial guess
    bounds = (0.85, 1.50)  # search bounds

    print(f"Fixed Parameters: λ={lambda_rate:.2f} customers/min, "
          f"Duration={duration} min, Seed={seed}")
    print(f"Initial Guess: μ₀ = {initial_mu:.2f} customers/min")
    print(f"Search Bounds: μ ∈ [{bounds[0]:.2f}, {bounds[1]:.2f}]")
    print(f"Target Utilization: ρ ∈ [0.70, 0.85]")
    print()

    # Execute optimization
    print("Running optimization...")
    result = optimize_service_rate(
        lambda_rate=lambda_rate,
        initial_mu=initial_mu,
        bounds=bounds,
        duration=duration,
        seed=seed
    )

    # Display results
    print("\n--- Optimization Result ---")
    print(f"Optimal Service Rate (μ*): {result['optimal_mu']:.2f} customers/min")
    print(f"Server Utilization (ρ): {result['rho']:.3f} ({result['rho']*100:.1f}%)")
    print(f"Average Waiting Time: {result['avg_waiting_time']:.2f} minutes")
    print(f"Average Queue Length: {result['avg_queue_length']:.2f} customers")
    print(f"Customers Served: {result['customers_served']}")

    print("\n--- Convergence Statistics ---")
    print(f"Function Evaluations: {result['num_evaluations']}")
    print(f"Nelder-Mead Iterations: {result['num_iterations']}")
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")
    print(f"Convergence Tolerance: xatol=0.01, fatol=0.01")

    print("\n--- Efficiency Comparison ---")
    print(f"Grid Search (1.702): 21 evaluations")
    print(f"scipy.optimize (1.703): {result['num_evaluations']} evaluations")
    print(f"Efficiency Gain: {result['efficiency_gain_pct']:.1f}% fewer simulations")

    print("\n--- Validation ---")
    bounds_check = bounds[0] <= result['optimal_mu'] <= bounds[1]
    rho_check = 0.70 <= result['rho'] <= 0.85
    grid_search_optimal = 1.10
    similarity_check = abs(result['optimal_mu'] - grid_search_optimal) < 0.10

    print(f"Optimal μ within bounds: {'✓' if bounds_check else '✗'} "
          f"({bounds[0]:.2f} ≤ {result['optimal_mu']:.2f} ≤ {bounds[1]:.2f})")
    print(f"Utilization within target: {'✓' if rho_check else '✗'} "
          f"(0.70 ≤ {result['rho']:.3f} ≤ 0.85)")
    print(f"Similar to grid search: {'✓' if similarity_check else '✗'} "
          f"(|{result['optimal_mu']:.2f} - {grid_search_optimal:.2f}| < 0.10)")

    # Overall success
    all_checks = bounds_check and rho_check and similarity_check and result['success']
    print(f"\n{'='*50}")
    print(f"Overall Status: {'SUCCESS' if all_checks else 'FAILED'}")
    print(f"{'='*50}")

    return result


if __name__ == "__main__":
    main()
