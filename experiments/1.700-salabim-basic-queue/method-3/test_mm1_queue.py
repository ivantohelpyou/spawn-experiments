"""
Test suite for M/M/1 Queue Simulation using TDD approach.
"""
import pytest


class TestParameterValidation:
    """Test parameter validation and warnings."""

    def test_unstable_system_warning(self, capsys):
        """Test that system warns when lambda >= mu (unstable)."""
        from mm1_queue import MM1QueueSimulation

        # Lambda = mu means rho = 1.0 (unstable)
        sim = MM1QueueSimulation(arrival_rate=1.0, service_rate=1.0)

        # Should print warning
        captured = capsys.readouterr()
        assert "WARNING" in captured.out or "unstable" in captured.out.lower()

    def test_stable_system_no_warning(self, capsys):
        """Test that stable system does not warn."""
        from mm1_queue import MM1QueueSimulation

        # Lambda < mu means rho < 1.0 (stable)
        sim = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0)

        # Should not print warning
        captured = capsys.readouterr()
        assert "WARNING" not in captured.out and "unstable" not in captured.out.lower()

    def test_default_parameters(self):
        """Test default parameter values."""
        from mm1_queue import MM1QueueSimulation

        sim = MM1QueueSimulation()

        assert sim.arrival_rate == 0.8
        assert sim.service_rate == 1.0
        assert sim.duration == 480
        assert sim.seed == 42


class TestSimulationRun:
    """Test simulation initialization and run."""

    def test_run_simulation(self):
        """Test that simulation runs without error."""
        from mm1_queue import MM1QueueSimulation

        sim = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0, duration=10)
        results = sim.run()

        # Should return results dictionary
        assert results is not None
        assert isinstance(results, dict)

    def test_simulation_creates_environment(self):
        """Test that simulation creates salabim environment."""
        from mm1_queue import MM1QueueSimulation

        sim = MM1QueueSimulation()

        # After instantiation, should have env attribute
        assert hasattr(sim, "env")
        assert sim.env is not None


class TestStatistics:
    """Test that simulation collects required statistics."""

    def test_results_contain_all_required_statistics(self):
        """Test that results include all required metrics."""
        from mm1_queue import MM1QueueSimulation

        sim = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0, duration=100, seed=42)
        results = sim.run()

        # Check all required statistics are present
        assert "total_arrivals" in results
        assert "total_served" in results
        assert "avg_waiting_time" in results
        assert "avg_queue_length" in results
        assert "server_utilization" in results
        assert "max_queue_length" in results

    def test_statistics_are_reasonable(self):
        """Test that statistics are within reasonable ranges."""
        from mm1_queue import MM1QueueSimulation

        sim = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0, duration=100, seed=42)
        results = sim.run()

        # All counts should be non-negative
        assert results["total_arrivals"] >= 0
        assert results["total_served"] >= 0
        assert results["avg_waiting_time"] >= 0
        assert results["avg_queue_length"] >= 0
        assert results["max_queue_length"] >= 0

        # Server utilization should be between 0 and 1
        assert 0 <= results["server_utilization"] <= 1


class TestReproducibility:
    """Test random seed reproducibility."""

    def test_same_seed_gives_same_results(self):
        """Test that same seed produces identical results."""
        from mm1_queue import MM1QueueSimulation

        sim1 = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0, duration=100, seed=42)
        results1 = sim1.run()

        sim2 = MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0, duration=100, seed=42)
        results2 = sim2.run()

        # Results should be identical
        assert results1["total_arrivals"] == results2["total_arrivals"]
        assert results1["total_served"] == results2["total_served"]
