"""
M/M/1 Queue Grid Search Optimizer

Finds optimal service rate (mu) that minimizes average waiting time
while maintaining server utilization between 70-85%.
"""
import salabim as sim
import pandas as pd
import numpy as np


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


def grid_search(lambda_rate, mu_range, duration, seed):
    """
    Run grid search over service rates.

    Args:
        lambda_rate: Arrival rate (fixed)
        mu_range: Array of service rates to test
        duration: Simulation duration
        seed: Random seed

    Returns:
        pandas.DataFrame with results
    """
    results = []

    for mu in mu_range:
        # Run simulation
        sim_obj = MM1QueueSimulation(
            arrival_rate=lambda_rate,
            service_rate=mu,
            duration=duration,
            seed=seed
        )
        sim_results = sim_obj.run()

        # Store results
        rho = lambda_rate / mu
        results.append({
            'mu': mu,
            'rho': rho,
            'avg_wait_time': sim_results['avg_waiting_time'],
            'avg_queue_length': sim_results['avg_queue_length'],
            'server_utilization': sim_results['server_utilization'],
            'total_arrivals': sim_results['total_arrivals'],
            'feasible': 0.70 <= rho <= 0.85
        })

    return pd.DataFrame(results)


def find_optimal(results_df, rho_min=0.70, rho_max=0.85):
    """
    Find optimal service rate from results.

    Args:
        results_df: DataFrame with grid search results
        rho_min: Minimum acceptable utilization
        rho_max: Maximum acceptable utilization

    Returns:
        dict with optimal solution
    """
    # Filter feasible solutions
    feasible = results_df[(results_df['rho'] >= rho_min) & (results_df['rho'] <= rho_max)]

    if len(feasible) == 0:
        return None

    # Find minimum wait time
    optimal_idx = feasible['avg_wait_time'].idxmin()
    optimal = feasible.loc[optimal_idx]

    return {
        'mu': optimal['mu'],
        'rho': optimal['rho'],
        'avg_wait_time': optimal['avg_wait_time'],
        'avg_queue_length': optimal['avg_queue_length'],
        'server_utilization': optimal['server_utilization']
    }


def print_results(results_df, optimal, lambda_rate, duration, seed):
    """Print formatted results."""
    print("\n" + "=" * 70)
    print("GRID SEARCH OPTIMIZATION RESULTS")
    print("=" * 70)

    print(f"\nSearch Space: μ ∈ [0.85, 1.50], step=0.05 ({len(results_df)} points)")
    print(f"Fixed Parameters: λ={lambda_rate}, Duration={duration} min, Seed={seed}")
    print(f"Target Utilization: 0.70 ≤ ρ ≤ 0.85")

    print("\n--- Results Table ---")
    print(results_df.to_string(index=False))

    if optimal:
        print("\n--- Optimal Solution ---")
        print(f"Best Service Rate (μ): {optimal['mu']:.2f} customers/minute")
        print(f"Server Utilization (ρ): {optimal['rho']:.3f} ({optimal['rho']*100:.1f}%)")
        print(f"Average Waiting Time: {optimal['avg_wait_time']:.2f} minutes")
        print(f"Average Queue Length: {optimal['avg_queue_length']:.2f} customers")

        print("\n--- Comparison ---")
        total_configs = len(results_df)
        feasible_configs = len(results_df[results_df['feasible']])
        print(f"Total Configurations Tested: {total_configs}")
        print(f"Feasible Configurations: {feasible_configs} (within target utilization)")

        # Calculate improvement
        feasible_df = results_df[results_df['feasible']]
        if len(feasible_df) > 1:
            worst_wait = feasible_df['avg_wait_time'].max()
            best_wait = optimal['avg_wait_time']
            improvement = ((worst_wait - best_wait) / worst_wait) * 100
            print(f"Best vs Worst (feasible): {improvement:.1f}% wait time improvement")
    else:
        print("\n--- No Feasible Solution Found ---")
        print("No service rate satisfies the utilization constraint.")

    print("=" * 70 + "\n")


def main():
    """Execute grid search optimization."""
    # Fixed parameters
    lambda_rate = 0.8
    duration = 480
    seed = 42

    # Search space - step 0.05 from 0.85 to 1.50 gives 14 points
    mu_range = np.arange(0.85, 1.51, 0.05)

    print("\nRunning Grid Search Optimization for M/M/1 Queue...")
    print(f"Testing {len(mu_range)} service rates: {mu_range[0]:.2f} to {mu_range[-1]:.2f}")

    # Run grid search
    results = grid_search(lambda_rate, mu_range, duration, seed)

    # Find optimal
    optimal = find_optimal(results)

    # Display results
    print_results(results, optimal, lambda_rate, duration, seed)


if __name__ == "__main__":
    main()
