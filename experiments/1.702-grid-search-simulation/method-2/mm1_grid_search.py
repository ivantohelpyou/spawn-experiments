"""
M/M/1 Queue Grid Search Optimizer

This module implements a grid search optimization system for finding optimal
parameters in an M/M/1 queueing system. It minimizes average customer waiting
time while maintaining server utilization within operational constraints.

M/M/1 Queue: Single-server queue with exponential interarrival times (Markovian
arrivals) and exponential service times (Markovian service).

Author: Method 2 (Specification-Driven)
Experiment: 1.702 - Grid Search + Simulation Integration
"""

import salabim as sim
import pandas as pd
import numpy as np
from typing import Dict, Optional


# ============================================================================
# Configuration Constants
# ============================================================================

LAMBDA_RATE = 0.8          # customers/minute (fixed demand)
DURATION = 480             # minutes (8 hours)
SEED = 42                  # reproducibility

MU_MIN = 0.85              # customers/minute
MU_MAX = 1.85              # customers/minute (gives 21 points with step 0.05)
MU_STEP = 0.05             # customers/minute

RHO_MIN = 0.70             # minimum utilization (70%)
RHO_MAX = 0.85             # maximum utilization (85%)

FLOAT_PRECISION = 3        # decimal places for display


# ============================================================================
# MM1Simulation Class
# ============================================================================

class MM1Simulation:
    """
    Encapsulates an M/M/1 queueing system simulation.

    This class implements a single-server queue with exponential interarrival
    and service times using the salabim discrete event simulation framework.

    Attributes:
        lambda_rate (float): Arrival rate (customers/minute)
        mu_rate (float): Service rate (customers/minute)
        duration (float): Simulation duration (minutes)
        seed (int): Random seed for reproducibility
    """

    def __init__(
        self,
        lambda_rate: float,
        mu_rate: float,
        duration: float,
        seed: int = 42
    ):
        """
        Initialize M/M/1 simulation with parameters.

        Args:
            lambda_rate: Arrival rate (customers/minute), must be > 0
            mu_rate: Service rate (customers/minute), must be > lambda_rate
            duration: Simulation duration (minutes), must be > 0
            seed: Random seed for reproducibility

        Raises:
            ValueError: If parameters violate constraints
        """
        # Validation
        if lambda_rate <= 0:
            raise ValueError(
                f"Arrival rate must be positive, got {lambda_rate}"
            )
        if mu_rate <= 0:
            raise ValueError(
                f"Service rate must be positive, got {mu_rate}"
            )
        if mu_rate <= lambda_rate:
            raise ValueError(
                f"Service rate ({mu_rate}) must exceed arrival rate "
                f"({lambda_rate})"
            )
        if duration <= 0:
            raise ValueError(f"Duration must be positive, got {duration}")

        self.lambda_rate = lambda_rate
        self.mu_rate = mu_rate
        self.duration = duration
        self.seed = seed

        # Statistics trackers (initialized during simulation)
        self.wait_times = []
        self.customer_count = 0
        self.queue = None
        self.env = None

    def run(self) -> Dict[str, float]:
        """
        Execute the M/M/1 simulation and collect statistics.

        Returns:
            Dictionary containing:
                - mu: Service rate used
                - rho: Server utilization (λ/μ)
                - avg_wait_time: Average waiting time in queue (minutes)
                - avg_queue_length: Average queue length (customers)
                - customers_served: Total customers processed
        """
        # Initialize salabim environment with yieldless disabled
        self.env = sim.Environment(
            trace=False,
            random_seed=self.seed,
            yieldless=False
        )

        # Create queue
        self.queue = sim.Queue('CustomerQueue', env=self.env)

        # Define simulation components
        self._define_components()

        # Run simulation
        self.env.run(till=self.duration)

        # Calculate and return statistics
        return self._calculate_statistics()

    def _define_components(self):
        """Define salabim components for the M/M/1 system."""

        # Reference to simulation for use in components
        simulation = self

        class Customer(sim.Component):
            """Represents a customer in the queue system."""

            def process(self):
                """Customer lifecycle: arrive, wait, get served, depart."""
                arrival_time = self.env.now()

                # Enter queue
                self.enter(simulation.queue)

                # Activate server if idle
                if simulation.server.ispassive():
                    simulation.server.activate()

                # Wait to be called by server
                yield self.passivate()

                # Record wait time (time spent in queue)
                wait_time = self.env.now() - arrival_time
                simulation.wait_times.append(wait_time)
                simulation.customer_count += 1

        class Server(sim.Component):
            """Represents the single server processing customers."""

            def process(self):
                """Server lifecycle: wait for customers, serve them."""
                while True:
                    # Wait if queue is empty
                    while len(simulation.queue) == 0:
                        yield self.passivate()

                    # Get next customer from queue
                    customer = simulation.queue.pop()

                    # Activate customer (ends their wait)
                    customer.activate()

                    # Serve customer (exponential service time)
                    service_time = sim.Exponential(
                        mean=1 / simulation.mu_rate,
                        env=self.env
                    )()
                    yield self.hold(service_time)

        class CustomerGenerator(sim.Component):
            """Generates customer arrivals."""

            def process(self):
                """Generate customers with exponential interarrival times."""
                while True:
                    # Create new customer
                    Customer(env=self.env)

                    # Wait for next arrival (exponential interarrival time)
                    interarrival = sim.Exponential(
                        mean=1 / simulation.lambda_rate,
                        env=self.env
                    )()
                    yield self.hold(interarrival)

        # Create and start components
        self.server = Server(env=self.env)
        CustomerGenerator(env=self.env)

    def _calculate_statistics(self) -> Dict[str, float]:
        """
        Calculate performance statistics from simulation results.

        Returns:
            Dictionary with simulation statistics
        """
        # Server utilization (theoretical)
        rho = self.lambda_rate / self.mu_rate

        # Average waiting time in queue
        if len(self.wait_times) > 0:
            avg_wait_time = sum(self.wait_times) / len(self.wait_times)
        else:
            avg_wait_time = 0.0

        # Average queue length using Little's Law: Lq = λ * Wq
        avg_queue_length = self.lambda_rate * avg_wait_time

        return {
            "mu": self.mu_rate,
            "rho": rho,
            "avg_wait_time": avg_wait_time,
            "avg_queue_length": avg_queue_length,
            "customers_served": self.customer_count
        }


# ============================================================================
# Grid Search Functions
# ============================================================================

def generate_grid(mu_min: float, mu_max: float, step: float) -> np.ndarray:
    """
    Generate grid of service rate values to search.

    Args:
        mu_min: Minimum service rate (inclusive)
        mu_max: Maximum service rate (inclusive)
        step: Step size between points

    Returns:
        NumPy array of service rates

    Raises:
        ValueError: If parameters are invalid
    """
    if mu_min <= 0 or mu_max <= 0:
        raise ValueError("Service rates must be positive")
    if mu_min >= mu_max:
        raise ValueError("mu_min must be less than mu_max")
    if step <= 0:
        raise ValueError("Step size must be positive")

    # Use arange with slightly extended upper bound to ensure mu_max included
    return np.arange(mu_min, mu_max + step/2, step)


def run_grid_search(
    lambda_rate: float,
    mu_grid: np.ndarray,
    duration: float,
    seed: int = 42,
    rho_min: float = 0.70,
    rho_max: float = 0.85
) -> pd.DataFrame:
    """
    Execute grid search across service rate parameter space.

    Runs M/M/1 simulation for each service rate in the grid and collects
    performance statistics. Marks configurations as feasible if utilization
    falls within the target range.

    Args:
        lambda_rate: Fixed arrival rate
        mu_grid: Array of service rates to test
        duration: Simulation duration per run
        seed: Random seed for reproducibility
        rho_min: Minimum acceptable utilization
        rho_max: Maximum acceptable utilization

    Returns:
        DataFrame with columns: mu, rho, avg_wait_time, avg_queue_length,
        customers_served, feasible
    """
    results = []

    print(f"Running grid search over {len(mu_grid)} configurations...")

    for idx, mu in enumerate(mu_grid):
        try:
            # Run simulation for this service rate
            sim_model = MM1Simulation(lambda_rate, mu, duration, seed)
            stats = sim_model.run()

            # Check feasibility
            feasible = (rho_min <= stats["rho"] <= rho_max)

            # Build result row
            row = {
                "mu": mu,
                "rho": stats["rho"],
                "avg_wait_time": stats["avg_wait_time"],
                "avg_queue_length": stats["avg_queue_length"],
                "customers_served": stats["customers_served"],
                "feasible": feasible
            }
            results.append(row)

            # Progress indicator every 5 simulations
            if (idx + 1) % 5 == 0:
                print(f"  Completed {idx + 1}/{len(mu_grid)} simulations...")

        except Exception as e:
            print(f"  Error at μ={mu}: {e}")
            continue

    print(f"Grid search complete. Tested {len(results)} configurations.\n")

    # Convert to DataFrame and sort by mu
    if len(results) == 0:
        # Return empty DataFrame with correct schema
        return pd.DataFrame(columns=[
            'mu', 'rho', 'avg_wait_time', 'avg_queue_length',
            'customers_served', 'feasible'
        ])

    df = pd.DataFrame(results)
    return df.sort_values("mu").reset_index(drop=True)


def find_optimal_solution(results_df: pd.DataFrame) -> Optional[Dict]:
    """
    Find optimal configuration from grid search results.

    Selects the configuration with minimum average waiting time among
    feasible solutions (those meeting utilization constraints).

    Args:
        results_df: DataFrame from run_grid_search()

    Returns:
        Dictionary with optimal solution details, or None if no feasible
        solutions exist
    """
    # Filter to feasible solutions
    feasible_df = results_df[results_df['feasible']].copy()

    if len(feasible_df) == 0:
        return None

    # Find row with minimum wait time
    optimal_idx = feasible_df['avg_wait_time'].idxmin()
    optimal_row = results_df.loc[optimal_idx]

    return {
        "mu": optimal_row["mu"],
        "rho": optimal_row["rho"],
        "avg_wait_time": optimal_row["avg_wait_time"],
        "avg_queue_length": optimal_row["avg_queue_length"],
        "feasible_count": len(feasible_df),
        "total_count": len(results_df)
    }


def print_summary_report(
    results_df: pd.DataFrame,
    optimal: Optional[Dict],
    lambda_rate: float,
    duration: float,
    seed: int
):
    """
    Print formatted summary report of grid search results.

    Args:
        results_df: Complete results DataFrame
        optimal: Optimal solution dictionary (or None)
        lambda_rate: Arrival rate used
        duration: Simulation duration used
        seed: Random seed used
    """
    print("=" * 70)
    print("Grid Search Optimization Results")
    print("=" * 70)

    # Search configuration
    mu_min = results_df['mu'].min()
    mu_max = results_df['mu'].max()
    count = len(results_df)

    print(f"\nSearch Space: μ ∈ [{mu_min:.2f}, {mu_max:.2f}], "
          f"step={MU_STEP:.2f} ({count} points)")
    print(f"Fixed Parameters: λ={lambda_rate}, Duration={duration} min, "
          f"Seed={seed}")
    print(f"Target Utilization: {RHO_MIN:.2f} ≤ ρ ≤ {RHO_MAX:.2f}")

    # Results table
    print("\n" + "-" * 70)
    print("Results Table")
    print("-" * 70)

    # Format DataFrame for display
    display_df = results_df.copy()
    display_df['feasible'] = display_df['feasible'].map(
        {True: 'Yes', False: 'No'}
    )

    # Set display options
    pd.set_option('display.float_format', lambda x: f'{x:.3f}')
    pd.set_option('display.max_rows', None)

    print(display_df.to_string(index=False))

    # Optimal solution
    print("\n" + "-" * 70)
    print("Optimal Solution")
    print("-" * 70)

    if optimal is None:
        print("No feasible solutions found!")
        print("(All configurations violate utilization constraints)")
    else:
        print(f"Best Service Rate (μ): {optimal['mu']:.3f} "
              f"customers/minute")
        print(f"Server Utilization (ρ): {optimal['rho']:.3f} "
              f"({optimal['rho']*100:.1f}%)")
        print(f"Average Waiting Time: {optimal['avg_wait_time']:.3f} minutes")
        print(f"Average Queue Length: {optimal['avg_queue_length']:.3f} "
              f"customers")

        # Comparison statistics
        print("\n" + "-" * 70)
        print("Summary Statistics")
        print("-" * 70)
        print(f"Total Configurations Tested: {optimal['total_count']}")
        print(f"Feasible Configurations: {optimal['feasible_count']}")

        # Calculate improvement
        feasible_df = results_df[results_df['feasible']]
        if len(feasible_df) > 1:
            worst_wait = feasible_df['avg_wait_time'].max()
            best_wait = optimal['avg_wait_time']
            improvement = ((worst_wait - best_wait) / worst_wait) * 100
            print(f"Improvement: {improvement:.1f}% faster than worst "
                  f"feasible option")

    print("=" * 70)


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """
    Main execution function for grid search optimization.

    Orchestrates the complete workflow:
    1. Generate parameter grid
    2. Run grid search simulations
    3. Find optimal solution
    4. Display results
    5. Validate correctness
    """
    print("\nM/M/1 Queue Grid Search Optimizer")
    print("Experiment 1.702 - Method 2 (Specification-Driven)\n")

    # Step 1: Generate grid
    mu_grid = generate_grid(MU_MIN, MU_MAX, MU_STEP)
    print(f"Generated grid: {len(mu_grid)} service rate values")
    print(f"Range: [{mu_grid[0]:.2f}, {mu_grid[-1]:.2f}]\n")

    # Step 2: Run grid search
    results_df = run_grid_search(
        lambda_rate=LAMBDA_RATE,
        mu_grid=mu_grid,
        duration=DURATION,
        seed=SEED,
        rho_min=RHO_MIN,
        rho_max=RHO_MAX
    )

    # Step 3: Find optimal solution
    optimal = find_optimal_solution(results_df)

    # Step 4: Display results
    print_summary_report(results_df, optimal, LAMBDA_RATE, DURATION, SEED)

    # Step 5: Validation
    print("\nValidation Checks:")
    print("-" * 70)

    # Check 1: All grid points executed
    expected_count = len(mu_grid)
    actual_count = len(results_df)
    check1 = (actual_count == expected_count)
    print(f"✓ Grid coverage: {actual_count}/{expected_count} points executed"
          if check1 else
          f"✗ Grid coverage: {actual_count}/{expected_count} points executed")

    # Check 2: Optimal solution exists and is feasible
    if optimal is not None:
        check2 = (RHO_MIN <= optimal['rho'] <= RHO_MAX)
        print(f"✓ Optimal is feasible: ρ={optimal['rho']:.3f} ∈ "
              f"[{RHO_MIN}, {RHO_MAX}]"
              if check2 else
              f"✗ Optimal violates constraints: ρ={optimal['rho']:.3f}")

        # Check 3: Theoretical validation (sample a few points)
        print("✓ Theoretical validation:")
        for _, row in results_df.head(3).iterrows():
            theoretical_rho = LAMBDA_RATE / row['mu']
            error = abs(row['rho'] - theoretical_rho)
            print(f"  μ={row['mu']:.2f}: ρ_sim={row['rho']:.3f}, "
                  f"ρ_theory={theoretical_rho:.3f}, error={error:.4f}")
    else:
        print("✗ No feasible solution found")

    print("-" * 70)
    print("\nOptimization complete!\n")


if __name__ == "__main__":
    main()
