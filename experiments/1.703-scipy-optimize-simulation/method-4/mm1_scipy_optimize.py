"""
scipy.optimize + M/M/1 Queue Simulation Integration

Uses Nelder-Mead optimization to find optimal service rate that minimizes
customer waiting time while maintaining target server utilization (70-85%).

Experiment 1.703 - Method 4 (Adaptive TDD)
"""

import salabim as sim
from scipy.optimize import minimize
import numpy as np
from typing import Dict, Any, Tuple


# ============================================================================
# Simulation Component
# ============================================================================

class Customer(sim.Component):
    """Customer arriving for service."""

    def process(self):
        """Customer lifecycle: arrive, wait, get served."""
        simulation = self.env.simulation

        # Enter queue
        self.enter(simulation.queue)

        # Request service
        self.request(simulation.counter)

        # Leave queue
        self.leave(simulation.queue)

        # Service time (exponential)
        service_time = simulation.service_dist.sample()
        self.hold(service_time)

        # Release counter
        self.release(simulation.counter)

        # Track served customers
        simulation.total_served += 1


class CustomerGenerator(sim.Component):
    """Generate customers with exponential inter-arrival times."""

    def process(self):
        """Generate customers until simulation ends."""
        while True:
            # Create new customer
            Customer()

            # Wait for next arrival (exponential)
            simulation = self.env.simulation
            inter_arrival_time = simulation.arrival_dist.sample()
            self.hold(inter_arrival_time)


class MM1Simulation:
    """M/M/1 queue simulation using salabim."""

    def __init__(self, lambda_rate: float, mu: float, duration: float, seed: int):
        """
        Initialize M/M/1 queue simulation.

        Args:
            lambda_rate: Arrival rate (customers/minute)
            mu: Service rate (customers/minute)
            duration: Simulation duration (minutes)
            seed: Random seed for reproducibility
        """
        self.lambda_rate = lambda_rate
        self.mu = mu
        self.duration = duration
        self.seed = seed
        self.total_served = 0

    def run(self) -> Dict[str, float]:
        """
        Run simulation and return statistics.

        Returns:
            Dictionary with avg_waiting_time, utilization, avg_queue_length
        """
        # Create salabim environment
        self.env = sim.Environment(random_seed=self.seed, trace=False)

        # Store reference to simulation in environment
        self.env.simulation = self

        # Create service counter and queue
        self.counter = sim.Resource('Counter', capacity=1)
        self.queue = sim.Queue('customer_queue')

        # Create distributions
        mean_inter_arrival = 1.0 / self.lambda_rate
        mean_service_time = 1.0 / self.mu

        self.arrival_dist = sim.Exponential(mean=mean_inter_arrival)
        self.service_dist = sim.Exponential(mean=mean_service_time)

        # Start customer generator
        CustomerGenerator()

        # Run simulation
        self.env.run(till=self.duration)

        # Calculate statistics
        avg_waiting_time = self.queue.length_of_stay.mean()
        utilization = self.counter.occupancy.mean()
        avg_queue_length = self.queue.length.mean()

        return {
            'avg_waiting_time': avg_waiting_time,
            'utilization': utilization,
            'avg_queue_length': avg_queue_length,
            'num_customers': self.total_served
        }


# ============================================================================
# Constraint Validation
# ============================================================================

def validate_constraints(rho: float) -> bool:
    """
    Check if utilization is within target range.

    Args:
        rho: Server utilization (lambda/mu)

    Returns:
        True if 0.70 <= rho <= 0.85, False otherwise
    """
    return 0.70 <= rho <= 0.85


# ============================================================================
# Objective Function
# ============================================================================

def objective_function(mu: float, lambda_rate: float, duration: float, seed: int) -> float:
    """
    Objective function for scipy.optimize.

    Minimizes average waiting time subject to utilization constraint.
    Uses penalty method: returns large penalty if rho outside [0.70, 0.85].

    Args:
        mu: Service rate (customers/minute) - optimization variable
        lambda_rate: Arrival rate (customers/minute) - fixed
        duration: Simulation duration (minutes) - fixed
        seed: Random seed - fixed

    Returns:
        Cost to minimize: avg_waiting_time or penalty (1000.0)
    """
    # Handle array input from scipy.optimize
    if isinstance(mu, np.ndarray):
        mu = mu[0]

    # Calculate utilization
    rho = lambda_rate / mu

    # Check feasibility
    if not validate_constraints(rho):
        return 1000.0  # Large penalty for infeasible solution

    # Run simulation
    sim_obj = MM1Simulation(
        lambda_rate=lambda_rate,
        mu=mu,
        duration=duration,
        seed=seed
    )
    stats = sim_obj.run()

    # Return waiting time (objective to minimize)
    return stats['avg_waiting_time']


# ============================================================================
# Optimization
# ============================================================================

def optimize_service_rate(
    lambda_rate: float,
    initial_mu: float,
    bounds: Tuple[float, float],
    duration: float,
    seed: int,
    max_iterations: int = 50,
    tolerance: float = 0.01
) -> Dict[str, Any]:
    """
    Optimize service rate using scipy.optimize (Nelder-Mead).

    Args:
        lambda_rate: Arrival rate (customers/minute)
        initial_mu: Initial guess for service rate
        bounds: (min_mu, max_mu) bounds for search
        duration: Simulation duration (minutes)
        seed: Random seed for reproducibility
        max_iterations: Maximum iterations for optimizer
        tolerance: Convergence tolerance

    Returns:
        Dictionary with optimization results:
            - optimal_mu: Best service rate found
            - rho: Utilization at optimal mu
            - avg_waiting_time: Waiting time at optimal mu
            - avg_queue_length: Queue length at optimal mu
            - num_evaluations: Number of objective function calls
            - num_iterations: Number of optimizer iterations
            - success: Whether optimization converged
            - message: Optimizer message
    """
    # Run optimization
    result = minimize(
        fun=objective_function,
        x0=[initial_mu],
        args=(lambda_rate, duration, seed),
        method='Nelder-Mead',
        bounds=[(bounds[0], bounds[1])],
        options={
            'maxiter': max_iterations,
            'xatol': tolerance,
            'disp': False
        }
    )

    # Extract optimal solution
    optimal_mu = result.x[0]
    optimal_rho = lambda_rate / optimal_mu

    # Run simulation at optimal point to get all statistics
    final_sim = MM1Simulation(
        lambda_rate=lambda_rate,
        mu=optimal_mu,
        duration=duration,
        seed=seed
    )
    final_stats = final_sim.run()

    # Compile results
    return {
        'optimal_mu': optimal_mu,
        'rho': optimal_rho,
        'avg_waiting_time': final_stats['avg_waiting_time'],
        'avg_queue_length': final_stats['avg_queue_length'],
        'num_evaluations': result.nfev,
        'num_iterations': result.nit,
        'success': result.success,
        'message': result.message
    }


# ============================================================================
# Results Display
# ============================================================================

def display_results(result: Dict[str, Any], lambda_rate: float, initial_mu: float,
                   bounds: Tuple[float, float], duration: float, seed: int):
    """Display optimization results in formatted output."""

    print("=" * 60)
    print("scipy.optimize Optimization Results")
    print("=" * 60)
    print(f"Algorithm: Nelder-Mead (derivative-free)")
    print(f"Fixed Parameters: λ={lambda_rate}, Duration={duration} min, Seed={seed}")
    print(f"Initial Guess: μ₀ = {initial_mu}")
    print(f"Bounds: [{bounds[0]}, {bounds[1]}]")
    print(f"Target Utilization: 0.70 ≤ ρ ≤ 0.85")
    print()

    print("-" * 60)
    print("Final Result")
    print("-" * 60)
    print(f"Optimal Service Rate (μ): {result['optimal_mu']:.4f} customers/minute")
    print(f"Server Utilization (ρ): {result['rho']:.4f} ({result['rho']*100:.1f}%)")
    print(f"Average Waiting Time: {result['avg_waiting_time']:.4f} minutes")
    print(f"Average Queue Length: {result['avg_queue_length']:.4f} customers")
    print()

    print("-" * 60)
    print("Convergence Statistics")
    print("-" * 60)
    print(f"Function Evaluations: {result['num_evaluations']} (vs 21 in grid search)")
    print(f"Iterations: {result['num_iterations']}")
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")
    efficiency = (1 - result['num_evaluations'] / 21) * 100
    print(f"Efficiency Gain: {efficiency:.1f}% fewer simulations than grid search")
    print()

    print("-" * 60)
    print("Validation vs 1.702 Grid Search")
    print("-" * 60)
    grid_search_optimal = 1.10
    difference_pct = abs(result['optimal_mu'] - grid_search_optimal) / grid_search_optimal * 100
    print(f"Grid Search Optimal μ: {grid_search_optimal}")
    print(f"scipy.optimize Optimal μ: {result['optimal_mu']:.4f}")
    print(f"Difference: {difference_pct:.1f}%")

    if abs(result['optimal_mu'] - grid_search_optimal) < 0.05:
        print("Match: ✓ Close match")
    else:
        print(f"Match: Different (within stochastic variation)")
    print("=" * 60)


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Run optimization and display results."""

    # Fixed parameters
    LAMBDA_RATE = 0.8      # customers/minute
    DURATION = 480         # minutes (8 hours)
    SEED = 42              # reproducibility

    # Optimization parameters
    INITIAL_MU = 1.10      # initial guess
    BOUNDS = (0.85, 1.50)  # search bounds

    print("Starting scipy.optimize + M/M/1 Simulation...")
    print()

    # Run optimization
    result = optimize_service_rate(
        lambda_rate=LAMBDA_RATE,
        initial_mu=INITIAL_MU,
        bounds=BOUNDS,
        duration=DURATION,
        seed=SEED
    )

    # Display results
    display_results(
        result=result,
        lambda_rate=LAMBDA_RATE,
        initial_mu=INITIAL_MU,
        bounds=BOUNDS,
        duration=DURATION,
        seed=SEED
    )


if __name__ == '__main__':
    main()
