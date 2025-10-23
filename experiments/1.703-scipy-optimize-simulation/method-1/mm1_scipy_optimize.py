"""
M/M/1 Queue scipy.optimize Optimizer

Uses scipy.optimize.minimize (Nelder-Mead) to find optimal service rate (mu)
that minimizes average waiting time while maintaining server utilization between 70-85%.
"""
import salabim as sim
from scipy.optimize import minimize
import numpy as np
import time


class Customer(sim.Component):
    """Customer component that arrives, waits, gets served, and leaves."""

    def setup(self, sim_object):
        self.sim_object = sim_object

    def process(self):
        arrival_time = self.env.now()
        self.sim_object.stats["total_arrivals"] += 1

        # Enter queue
        yield self.request(self.sim_object.server)

        # Record waiting time
        wait_time = self.env.now() - arrival_time
        self.sim_object.stats["total_wait_time"] += wait_time
        self.sim_object.stats["wait_times"].append(wait_time)

        # Service
        service_time = self.sim_object.env.Exponential(1 / self.sim_object.service_rate).sample()
        yield self.hold(service_time)

        # Release server
        self.release(self.sim_object.server)
        self.sim_object.stats["total_served"] += 1


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times."""

    def setup(self, sim_object):
        self.sim_object = sim_object

    def process(self):
        while True:
            Customer(sim_object=self.sim_object)
            inter_arrival_time = self.env.Exponential(1 / self.sim_object.arrival_rate).sample()
            yield self.hold(inter_arrival_time)


class MM1QueueSimulation:
    """M/M/1 Queue Simulation."""

    def __init__(self, arrival_rate, service_rate, duration, seed):
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.duration = duration
        self.seed = seed
        self.rho = arrival_rate / service_rate

        sim.yieldless(False)
        self.env = sim.Environment(random_seed=seed, trace=False)
        self.server = sim.Resource(name="Server", capacity=1, env=self.env)

        self.stats = {
            "total_arrivals": 0,
            "total_served": 0,
            "total_wait_time": 0.0,
            "wait_times": [],
        }

    def run(self):
        """Run simulation and return results."""
        CustomerGenerator(sim_object=self)
        self.env.run(till=self.duration)

        avg_waiting_time = (
            self.stats["total_wait_time"] / self.stats["total_arrivals"]
            if self.stats["total_arrivals"] > 0
            else 0.0
        )

        avg_queue_length = self.server.requesters().length.mean()
        server_utilization = self.server.occupancy.mean()

        return {
            "avg_waiting_time": avg_waiting_time,
            "avg_queue_length": avg_queue_length,
            "server_utilization": server_utilization,
            "total_arrivals": self.stats["total_arrivals"],
        }


def objective_function(mu_array, lambda_rate, duration, seed, rho_min=0.70, rho_max=0.85):
    """
    Objective function for scipy.optimize.

    Args:
        mu_array: Service rate (as array for scipy)
        lambda_rate: Arrival rate (fixed)
        duration: Simulation duration (fixed)
        seed: Random seed (fixed)
        rho_min: Minimum acceptable utilization
        rho_max: Maximum acceptable utilization

    Returns:
        cost: Average waiting time (to minimize) or penalty if infeasible
    """
    mu = mu_array[0]  # Extract scalar from array

    # Calculate utilization
    rho = lambda_rate / mu

    # Check feasibility - return penalty if outside target
    if rho < rho_min or rho > rho_max:
        return 1000.0  # Large penalty

    # Run simulation
    sim_obj = MM1QueueSimulation(
        arrival_rate=lambda_rate,
        service_rate=mu,
        duration=duration,
        seed=seed
    )
    results = sim_obj.run()

    # Return waiting time to minimize
    return results['avg_waiting_time']


def optimize_service_rate(lambda_rate, initial_mu, bounds, duration, seed):
    """
    Optimize service rate using scipy.optimize.minimize.

    Args:
        lambda_rate: Arrival rate (fixed)
        initial_mu: Initial guess for service rate
        bounds: Tuple (min_mu, max_mu)
        duration: Simulation duration
        seed: Random seed

    Returns:
        dict with optimization results
    """
    print("\n" + "=" * 70)
    print("scipy.optimize OPTIMIZATION - M/M/1 Queue")
    print("=" * 70)

    print(f"\nAlgorithm: Nelder-Mead (derivative-free)")
    print(f"Fixed Parameters: lambda={lambda_rate}, Duration={duration} min, Seed={seed}")
    print(f"Initial Guess: mu_0 = {initial_mu}")
    print(f"Bounds: [{bounds[0]}, {bounds[1]}]")
    print(f"Target Utilization: 0.70 <= rho <= 0.85")

    print("\nRunning optimization...")

    # Track function evaluations
    eval_count = [0]
    eval_history = []

    def wrapped_objective(mu_array):
        eval_count[0] += 1
        cost = objective_function(mu_array, lambda_rate, duration, seed)
        mu = mu_array[0]
        rho = lambda_rate / mu
        feasible = 0.70 <= rho <= 0.85
        eval_history.append({
            'iteration': eval_count[0],
            'mu': mu,
            'cost': cost,
            'rho': rho,
            'feasible': feasible
        })
        print(f"  Eval {eval_count[0]:2d}: mu={mu:.4f}, rho={rho:.4f}, cost={cost:.4f}, feasible={feasible}")
        return cost

    # Run optimization
    start_time = time.time()
    result = minimize(
        fun=wrapped_objective,
        x0=[initial_mu],
        args=(),
        method='Nelder-Mead',
        bounds=[(bounds[0], bounds[1])],
        options={'maxiter': 50, 'xatol': 0.01}
    )
    elapsed_time = time.time() - start_time

    # Extract optimal solution
    optimal_mu = result.x[0]
    optimal_rho = lambda_rate / optimal_mu

    # Run final simulation with optimal parameters
    final_sim = MM1QueueSimulation(
        arrival_rate=lambda_rate,
        service_rate=optimal_mu,
        duration=duration,
        seed=seed
    )
    final_results = final_sim.run()

    return {
        'success': result.success,
        'optimal_mu': optimal_mu,
        'rho': optimal_rho,
        'avg_wait_time': final_results['avg_waiting_time'],
        'avg_queue_length': final_results['avg_queue_length'],
        'server_utilization': final_results['server_utilization'],
        'num_evaluations': result.nfev,
        'num_iterations': result.nit,
        'message': result.message,
        'elapsed_time': elapsed_time,
        'eval_history': eval_history
    }


def print_results(opt_result):
    """Print formatted optimization results."""
    print("\n" + "=" * 70)
    print("OPTIMIZATION RESULTS")
    print("=" * 70)

    print("\n--- Final Result ---")
    print(f"Optimal Service Rate (mu): {opt_result['optimal_mu']:.4f} customers/minute")
    print(f"Server Utilization (rho): {opt_result['rho']:.4f} ({opt_result['rho']*100:.1f}%)")
    print(f"Average Waiting Time: {opt_result['avg_wait_time']:.4f} minutes")
    print(f"Average Queue Length: {opt_result['avg_queue_length']:.4f} customers")
    print(f"Server Utilization (measured): {opt_result['server_utilization']:.4f}")

    print("\n--- Convergence Statistics ---")
    print(f"Function Evaluations: {opt_result['num_evaluations']}")
    print(f"Iterations: {opt_result['num_iterations']}")
    print(f"Success: {opt_result['success']}")
    print(f"Message: {opt_result['message']}")
    print(f"Elapsed Time: {opt_result['elapsed_time']:.2f} seconds")

    print("\n--- Efficiency Comparison ---")
    grid_search_evals = 21  # From experiment 1.702
    efficiency_gain = ((grid_search_evals - opt_result['num_evaluations']) / grid_search_evals) * 100
    print(f"Grid Search Evaluations (1.702): {grid_search_evals}")
    print(f"scipy.optimize Evaluations: {opt_result['num_evaluations']}")
    print(f"Efficiency Gain: {efficiency_gain:.1f}% fewer simulations")

    print("\n--- Validation ---")
    grid_search_optimal_mu = 1.10  # From experiment 1.702
    difference = abs(opt_result['optimal_mu'] - grid_search_optimal_mu)
    percent_diff = (difference / grid_search_optimal_mu) * 100
    print(f"Grid Search Optimal mu (1.702): {grid_search_optimal_mu:.2f}")
    print(f"scipy.optimize Optimal mu: {opt_result['optimal_mu']:.4f}")
    print(f"Absolute Difference: {difference:.4f}")
    print(f"Relative Difference: {percent_diff:.2f}%")

    # Check if within target utilization
    within_target = 0.70 <= opt_result['rho'] <= 0.85
    print(f"Within Target Utilization [0.70, 0.85]: {within_target}")

    print("\n" + "=" * 70 + "\n")


def main():
    """Execute scipy.optimize optimization."""
    # Fixed parameters from specification
    lambda_rate = 0.8
    initial_mu = 1.10
    bounds = (0.85, 1.50)
    duration = 480
    seed = 42

    # Run optimization
    opt_result = optimize_service_rate(
        lambda_rate=lambda_rate,
        initial_mu=initial_mu,
        bounds=bounds,
        duration=duration,
        seed=seed
    )

    # Display results
    print_results(opt_result)

    # Verify success criteria
    assert opt_result['success'], "Optimization did not converge"
    assert bounds[0] <= opt_result['optimal_mu'] <= bounds[1], "Optimal mu outside bounds"
    assert 0.70 <= opt_result['rho'] <= 0.85, "Optimal rho outside target"

    print("All validation checks passed!")


if __name__ == "__main__":
    main()
