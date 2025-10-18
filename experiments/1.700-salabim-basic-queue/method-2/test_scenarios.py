"""
Test different scenarios for the M/M/1 simulation.
"""

from mm1_simulation import run_mm1_simulation
import warnings

def test_light_load():
    """Test with light load (ρ = 0.3)"""
    print("\n" + "="*80)
    print("TEST 1: Light Load (ρ = 0.3)")
    print("="*80)
    results = run_mm1_simulation(
        arrival_rate=0.3,
        service_rate=1.0,
        sim_duration=480.0,
        random_seed=42,
        verbose=True
    )
    print(f"\nAssertion checks:")
    print(f"  - Low waiting time: {results['avg_waiting_time']} < 2.0? {results['avg_waiting_time'] < 2.0}")
    print(f"  - Low utilization: {results['server_utilization']} < 0.5? {results['server_utilization'] < 0.5}")

def test_heavy_load():
    """Test with heavy load (ρ = 0.95)"""
    print("\n" + "="*80)
    print("TEST 2: Heavy Load (ρ = 0.95)")
    print("="*80)
    results = run_mm1_simulation(
        arrival_rate=0.95,
        service_rate=1.0,
        sim_duration=480.0,
        random_seed=42,
        verbose=True
    )
    print(f"\nAssertion checks:")
    print(f"  - High waiting time: {results['avg_waiting_time']} > 5.0? {results['avg_waiting_time'] > 5.0}")
    print(f"  - High utilization: {results['server_utilization']} > 0.9? {results['server_utilization'] > 0.9}")

def test_unstable_system():
    """Test with unstable system (ρ = 1.2) - should warn"""
    print("\n" + "="*80)
    print("TEST 3: Unstable System (ρ = 1.2) - Expect Warning")
    print("="*80)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        results = run_mm1_simulation(
            arrival_rate=1.2,
            service_rate=1.0,
            sim_duration=480.0,
            random_seed=42,
            verbose=True
        )
        print(f"\nAssertion checks:")
        print(f"  - Warning issued: {len(w) > 0}")
        if len(w) > 0:
            print(f"  - Warning message: {w[0].message}")

def test_reproducibility():
    """Test that same seed produces same results"""
    print("\n" + "="*80)
    print("TEST 4: Reproducibility (same seed = same results)")
    print("="*80)
    results1 = run_mm1_simulation(
        arrival_rate=0.8,
        service_rate=1.0,
        sim_duration=480.0,
        random_seed=123,
        verbose=False
    )
    results2 = run_mm1_simulation(
        arrival_rate=0.8,
        service_rate=1.0,
        sim_duration=480.0,
        random_seed=123,
        verbose=False
    )
    print(f"Run 1 - Customers arrived: {results1['customers_arrived']}, Avg wait: {results1['avg_waiting_time']:.2f}")
    print(f"Run 2 - Customers arrived: {results2['customers_arrived']}, Avg wait: {results2['avg_waiting_time']:.2f}")
    print(f"\nAssertion checks:")
    print(f"  - Same arrivals: {results1['customers_arrived'] == results2['customers_arrived']}")
    print(f"  - Same avg wait: {abs(results1['avg_waiting_time'] - results2['avg_waiting_time']) < 0.001}")

if __name__ == "__main__":
    print("M/M/1 QUEUE SIMULATION - TEST SUITE")
    print("="*80)

    test_light_load()
    test_heavy_load()
    test_unstable_system()
    test_reproducibility()

    print("\n" + "="*80)
    print("ALL TESTS COMPLETED")
    print("="*80)
