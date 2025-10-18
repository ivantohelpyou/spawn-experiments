#!/usr/bin/env python3
"""
Example usage of M/M/1 Queue Simulation
Demonstrates the simulation with default parameters
"""

from mm1_queue import MM1QueueSimulation


def main():
    """Run example M/M/1 queue simulation"""

    # Create and run simulation with default parameters
    print("Running M/M/1 Queue Simulation...")
    print("="*60)

    sim = MM1QueueSimulation(
        arrival_rate=0.8,    # 0.8 customers/minute
        service_rate=1.0,    # 1.0 customers/minute
        duration=480,        # 8 hours (480 minutes)
        random_seed=42       # For reproducibility
    )

    # Run simulation and display results
    sim.run()
    print(sim.display_results())

    # Calculate theoretical values for comparison
    rho = sim.arrival_rate / sim.service_rate
    theoretical_L_q = (rho ** 2) / (1 - rho)  # Average queue length
    theoretical_W_q = theoretical_L_q / sim.arrival_rate  # Average waiting time

    print("\nTheoretical M/M/1 Values (for comparison):")
    print(f"  Expected ρ:           {rho:.4f}")
    print(f"  Expected Lq:          {theoretical_L_q:.4f} customers")
    print(f"  Expected Wq:          {theoretical_W_q:.4f} minutes")
    print()


if __name__ == "__main__":
    main()
