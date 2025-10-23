"""
M/M/1 Queue Grid Search Optimizer

Finds optimal service rate (μ) to minimize waiting time
while maintaining target server utilization (0.70 ≤ ρ ≤ 0.85)
"""

import warnings
import numpy as np
import pandas as pd
import salabim as sim


# ============================================================================
# M/M/1 Queue Simulation (Reused from 1.700)
# ============================================================================

class Customer(sim.Component):
    """A customer arriving at the queue"""

    def process(self):
        """Customer lifecycle: arrive, wait, get served, leave"""
        simulation = self.env.simulation

        # Record arrival
        simulation.total_arrivals += 1

        # Enter queue
        self.enter(simulation.queue)

        # Track max queue length
        current_queue_length = len(simulation.queue)
        if current_queue_length > simulation.max_queue_length:
            simulation.max_queue_length = current_queue_length

        # Request server
        self.request(simulation.server)

        # Leave queue, start service
        self.leave(simulation.queue)

        # Service time (exponential)
        service_time = simulation.service_time_dist.sample()
        self.hold(service_time)

        # Release server
        self.release(simulation.server)

        # Record served
        simulation.total_served += 1


class CustomerGenerator(sim.Component):
    """Generates customers with exponential inter-arrival times"""

    def process(self):
        """Generate customers until simulation ends"""
        while True:
            # Create new customer
            Customer()

            # Wait for next arrival (exponential)
            simulation = self.env.simulation
            inter_arrival_time = simulation.inter_arrival_dist.sample()
            self.hold(inter_arrival_time)


class MM1QueueSimulation:
    """M/M/1 queue simulation with exponential arrivals and service"""

    def __init__(
        self,
        arrival_rate=0.8,
        service_rate=1.0,
        duration=480,
        random_seed=42
    ):
        """
        Initialize M/M/1 queue simulation

        Args:
            arrival_rate: Customer arrival rate (λ) in customers/minute
            service_rate: Service rate (μ) in customers/minute
            duration: Simulation duration in minutes
            random_seed: Random seed for reproducibility
        """
        # Validate parameters
        if arrival_rate <= 0:
            raise ValueError("arrival_rate must be positive")
        if service_rate <= 0:
            raise ValueError("service_rate must be positive")
        if duration <= 0:
            raise ValueError("duration must be positive")

        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.duration = duration
        self.random_seed = random_seed

        # Check system stability: ρ = λ/μ should be < 1.0
        rho = arrival_rate / service_rate
        if rho >= 1.0:
            warnings.warn(
                f"System is unstable (ρ = λ/μ = {rho:.2f} >= 1.0). "
                f"Queue will grow without bound.",
                UserWarning
            )

        # Statistics (will be populated after run)
        self.total_arrivals = 0
        self.total_served = 0
        self.avg_waiting_time = 0.0
        self.avg_queue_length = 0.0
        self.server_utilization = 0.0
        self.max_queue_length = 0

        # Salabim environment (created during run)
        self.env = None
        self.queue = None
        self.server = None
        self.inter_arrival_dist = None
        self.service_time_dist = None

    def run(self):
        """Run the simulation"""
        # Create salabim environment
        self.env = sim.Environment(random_seed=self.random_seed, trace=False)

        # Store reference to simulation in environment for components to access
        self.env.simulation = self

        # Create queue and server
        self.queue = sim.Queue('customer_queue')
        self.server = sim.Resource('server', capacity=1)

        # Create distributions (mean inter-arrival = 1/λ, mean service = 1/μ)
        mean_inter_arrival = 1.0 / self.arrival_rate
        mean_service_time = 1.0 / self.service_rate

        self.inter_arrival_dist = sim.Exponential(mean=mean_inter_arrival)
        self.service_time_dist = sim.Exponential(mean=mean_service_time)

        # Store distributions and queue in env for components to access
        self.env.inter_arrival_dist = self.inter_arrival_dist
        self.env.service_time_dist = self.service_time_dist
        self.env.queue = self.queue
        self.env.server = self.server

        # Start customer generator
        CustomerGenerator()

        # Run simulation
        self.env.run(till=self.duration)

        # Calculate averages
        if self.total_served > 0:
            # Average waiting time from queue statistics
            self.avg_waiting_time = self.queue.length_of_stay.mean()

            # Average queue length
            self.avg_queue_length = self.queue.length.mean()

            # Server utilization
            self.server_utilization = self.server.occupancy.mean()

        return self


# ============================================================================
# Grid Search Functions
# ============================================================================

def grid_search(lambda_rate, mu_range, duration, seed):
    """
    Perform grid search over service rates (μ) to find optimal configuration

    Args:
        lambda_rate: Arrival rate (λ) in customers/minute
        mu_range: Array of service rates (μ) to test
        duration: Simulation duration in minutes
        seed: Random seed for reproducibility

    Returns:
        pandas.DataFrame with columns:
            - mu: Service rate
            - rho: Utilization (λ/μ)
            - avg_waiting_time: Average waiting time in queue
            - avg_queue_length: Average queue length
            - feasible: True if 0.70 ≤ ρ ≤ 0.85
    """
    results = []

    for mu in mu_range:
        # Calculate theoretical utilization
        rho = lambda_rate / mu

        # Run simulation
        sim_obj = MM1QueueSimulation(
            arrival_rate=lambda_rate,
            service_rate=mu,
            duration=duration,
            random_seed=seed
        )
        sim_obj.run()

        # Check feasibility (0.70 ≤ ρ ≤ 0.85)
        feasible = 0.70 <= rho <= 0.85

        # Store results
        results.append({
            'mu': float(mu),
            'rho': float(rho),
            'avg_waiting_time': float(sim_obj.avg_waiting_time),
            'avg_queue_length': float(sim_obj.avg_queue_length),
            'feasible': feasible
        })

    # Convert to DataFrame
    df = pd.DataFrame(results)

    return df


def find_optimal(results_df, rho_min=0.70, rho_max=0.85):
    """
    Find optimal configuration with minimum waiting time within feasible region

    Args:
        results_df: DataFrame from grid_search()
        rho_min: Minimum acceptable utilization
        rho_max: Maximum acceptable utilization

    Returns:
        Dictionary with optimal configuration, or None if no feasible solutions
    """
    # Filter feasible solutions
    feasible = results_df[results_df['feasible'] == True]

    if len(feasible) == 0:
        # No feasible solutions
        return None

    # Find minimum waiting time
    optimal_idx = feasible['avg_waiting_time'].idxmin()
    optimal_row = results_df.loc[optimal_idx]

    # Convert to dictionary
    return {
        'mu': optimal_row['mu'],
        'rho': optimal_row['rho'],
        'avg_waiting_time': optimal_row['avg_waiting_time'],
        'avg_queue_length': optimal_row['avg_queue_length']
    }


def display_summary(results_df, optimal, lambda_rate):
    """
    Display formatted summary of grid search results

    Args:
        results_df: DataFrame from grid_search()
        optimal: Dictionary from find_optimal()
        lambda_rate: Arrival rate used

    Returns:
        Formatted string with summary
    """
    total_configs = len(results_df)
    feasible_count = results_df['feasible'].sum()

    # Build summary string
    summary = f"""
{'='*70}
Grid Search Optimization Results
{'='*70}

Search Space: μ ∈ [{results_df['mu'].min():.2f}, {results_df['mu'].max():.2f}], step=0.05 ({total_configs} points)
Fixed Parameters: λ={lambda_rate:.2f}, Duration=480 min, Seed=42
Target Utilization: 0.70 ≤ ρ ≤ 0.85

"""

    if optimal is not None:
        summary += f"""--- Optimal Solution ---
Best Service Rate (μ): {optimal['mu']:.2f} customers/minute
Server Utilization (ρ): {optimal['rho']:.3f} ({optimal['rho']*100:.1f}%)
Average Waiting Time: {optimal['avg_waiting_time']:.2f} minutes
Average Queue Length: {optimal['avg_queue_length']:.2f} customers

"""
    else:
        summary += """--- Optimal Solution ---
No feasible solution found within target utilization range.

"""

    summary += f"""--- Comparison ---
Total Configurations Tested: {total_configs}
Feasible Configurations: {feasible_count} (within target utilization)
"""

    if optimal is not None and feasible_count > 1:
        feasible = results_df[results_df['feasible'] == True]
        worst_wt = feasible['avg_waiting_time'].max()
        best_wt = optimal['avg_waiting_time']
        improvement = ((worst_wt - best_wt) / worst_wt) * 100

        summary += f"Best vs Worst (feasible): {improvement:.1f}% wait time improvement\n"

    summary += f"\n{'='*70}\n"

    return summary


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Run grid search optimization"""
    # Fixed parameters
    LAMBDA_RATE = 0.8  # customers/minute
    DURATION = 480     # minutes (8 hours)
    SEED = 42

    # Search space (14 points from 0.85 to 1.50 with step 0.05)
    mu_range = np.arange(0.85, 1.51, 0.05)

    print("Running grid search optimization...")
    print(f"Testing {len(mu_range)} service rate configurations...\n")

    # Execute grid search
    results = grid_search(
        lambda_rate=LAMBDA_RATE,
        mu_range=mu_range,
        duration=DURATION,
        seed=SEED
    )

    # Find optimal
    optimal = find_optimal(results, rho_min=0.70, rho_max=0.85)

    # Display results
    print("\n--- Results Table ---")
    pd.set_option('display.max_rows', None)
    pd.set_option('display.float_format', '{:.4f}'.format)
    print(results[['mu', 'rho', 'avg_waiting_time', 'avg_queue_length', 'feasible']].to_string(index=False))
    print()

    # Display summary
    summary = display_summary(results, optimal, LAMBDA_RATE)
    print(summary)

    return results, optimal


if __name__ == "__main__":
    results, optimal = main()
