"""
Test suite for M/M/1 Queue Simulation
Using Adaptive TDD: Full testing with strategic validation
"""

import pytest
import warnings
from mm1_queue import MM1QueueSimulation


class TestParameterValidation:
    """Test parameter validation including stability checks"""

    def test_valid_parameters(self):
        """Test that valid parameters are accepted"""
        sim = MM1QueueSimulation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=480,
            random_seed=42
        )
        assert sim.arrival_rate == 0.8
        assert sim.service_rate == 1.0
        assert sim.duration == 480
        assert sim.random_seed == 42

    def test_default_parameters(self):
        """Test default parameter values"""
        sim = MM1QueueSimulation()
        assert sim.arrival_rate == 0.8
        assert sim.service_rate == 1.0
        assert sim.duration == 480
        assert sim.random_seed == 42

    def test_negative_arrival_rate_raises_error(self):
        """Test that negative arrival rate raises ValueError"""
        with pytest.raises(ValueError, match="arrival_rate must be positive"):
            MM1QueueSimulation(arrival_rate=-0.5)

    def test_zero_arrival_rate_raises_error(self):
        """Test that zero arrival rate raises ValueError"""
        with pytest.raises(ValueError, match="arrival_rate must be positive"):
            MM1QueueSimulation(arrival_rate=0.0)

    def test_negative_service_rate_raises_error(self):
        """Test that negative service rate raises ValueError"""
        with pytest.raises(ValueError, match="service_rate must be positive"):
            MM1QueueSimulation(service_rate=-1.0)

    def test_zero_service_rate_raises_error(self):
        """Test that zero service rate raises ValueError"""
        with pytest.raises(ValueError, match="service_rate must be positive"):
            MM1QueueSimulation(service_rate=0.0)

    def test_negative_duration_raises_error(self):
        """Test that negative duration raises ValueError"""
        with pytest.raises(ValueError, match="duration must be positive"):
            MM1QueueSimulation(duration=-100)

    def test_zero_duration_raises_error(self):
        """Test that zero duration raises ValueError"""
        with pytest.raises(ValueError, match="duration must be positive"):
            MM1QueueSimulation(duration=0)

    def test_unstable_system_warning_when_rho_equals_one(self):
        """Test warning when ρ = λ/μ = 1.0 (critical stability)"""
        with pytest.warns(UserWarning, match=r"System is unstable.*ρ.*1\.00"):
            MM1QueueSimulation(arrival_rate=1.0, service_rate=1.0)

    def test_unstable_system_warning_when_rho_greater_than_one(self):
        """Test warning when ρ = λ/μ > 1.0 (unstable)"""
        with pytest.warns(UserWarning, match=r"System is unstable.*ρ.*1\.25"):
            MM1QueueSimulation(arrival_rate=1.25, service_rate=1.0)

    def test_stable_system_no_warning(self):
        """Test no warning when ρ < 1.0 (stable)"""
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # Convert warnings to errors
            # This should not raise if no warning
            MM1QueueSimulation(arrival_rate=0.8, service_rate=1.0)


class TestSimulationExecution:
    """Test simulation execution and basic functionality"""

    def test_run_method_exists(self):
        """Test that simulation has a run method"""
        sim = MM1QueueSimulation()
        assert hasattr(sim, 'run')
        assert callable(sim.run)

    def test_run_returns_self_for_chaining(self):
        """Test that run() returns self for method chaining"""
        sim = MM1QueueSimulation(duration=10)
        result = sim.run()
        assert result is sim

    def test_simulation_runs_without_error(self):
        """Test that simulation runs to completion without errors"""
        sim = MM1QueueSimulation(duration=10, random_seed=42)
        sim.run()
        # Should not raise any exceptions

    def test_total_arrivals_populated_after_run(self):
        """Test that total_arrivals is populated after simulation"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        assert sim.total_arrivals > 0

    def test_total_served_populated_after_run(self):
        """Test that total_served is populated after simulation"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        assert sim.total_served > 0

    def test_total_served_less_than_or_equal_arrivals(self):
        """Test that served customers <= arrived customers"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        assert sim.total_served <= sim.total_arrivals

    def test_statistics_populated_after_run(self):
        """Test that all statistics are populated after run"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        assert sim.avg_waiting_time >= 0
        assert sim.avg_queue_length >= 0
        assert 0 <= sim.server_utilization <= 1.0
        assert sim.max_queue_length >= 0


class TestReproducibility:
    """Test that simulations are reproducible with same seed - VALIDATED"""

    def test_same_seed_produces_same_arrivals(self):
        """Test that same seed produces identical number of arrivals"""
        sim1 = MM1QueueSimulation(duration=100, random_seed=42)
        sim1.run()

        sim2 = MM1QueueSimulation(duration=100, random_seed=42)
        sim2.run()

        assert sim1.total_arrivals == sim2.total_arrivals

    def test_same_seed_produces_same_served(self):
        """Test that same seed produces identical number served"""
        sim1 = MM1QueueSimulation(duration=100, random_seed=42)
        sim1.run()

        sim2 = MM1QueueSimulation(duration=100, random_seed=42)
        sim2.run()

        assert sim1.total_served == sim2.total_served

    def test_same_seed_produces_same_statistics(self):
        """Test that same seed produces identical statistics"""
        sim1 = MM1QueueSimulation(duration=100, random_seed=42)
        sim1.run()

        sim2 = MM1QueueSimulation(duration=100, random_seed=42)
        sim2.run()

        assert sim1.avg_waiting_time == sim2.avg_waiting_time
        assert sim1.avg_queue_length == sim2.avg_queue_length
        assert sim1.server_utilization == sim2.server_utilization
        assert sim1.max_queue_length == sim2.max_queue_length

    def test_different_seed_produces_different_results(self):
        """Test that different seeds produce different results"""
        sim1 = MM1QueueSimulation(duration=100, random_seed=42)
        sim1.run()

        sim2 = MM1QueueSimulation(duration=100, random_seed=99)
        sim2.run()

        # At least one statistic should differ
        assert (
            sim1.total_arrivals != sim2.total_arrivals or
            sim1.avg_waiting_time != sim2.avg_waiting_time or
            sim1.avg_queue_length != sim2.avg_queue_length
        )


class TestStatisticalValidation:
    """Test that statistics align with M/M/1 theory - VALIDATED"""

    def test_server_utilization_approximates_rho(self):
        """Test that server utilization ≈ ρ = λ/μ for long run"""
        arrival_rate = 0.8
        service_rate = 1.0
        expected_rho = arrival_rate / service_rate  # 0.8

        sim = MM1QueueSimulation(
            arrival_rate=arrival_rate,
            service_rate=service_rate,
            duration=10000,  # Long simulation
            random_seed=42
        )
        sim.run()

        # Should be within 10% of theoretical value
        assert abs(sim.server_utilization - expected_rho) < 0.1

    def test_avg_queue_length_reasonable_range(self):
        """Test that average queue length is in reasonable range"""
        # For ρ = 0.8, theoretical L_q = ρ²/(1-ρ) = 0.64/0.2 = 3.2
        sim = MM1QueueSimulation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=10000,
            random_seed=42
        )
        sim.run()

        # Average queue length should be positive and reasonable
        assert 0 <= sim.avg_queue_length < 10

    def test_avg_waiting_time_positive(self):
        """Test that average waiting time is positive"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        assert sim.avg_waiting_time > 0

    def test_higher_arrival_rate_increases_waiting_time(self):
        """Test that higher arrival rate increases waiting time"""
        sim_low = MM1QueueSimulation(
            arrival_rate=0.5,
            service_rate=1.0,
            duration=5000,
            random_seed=42
        )
        sim_low.run()

        sim_high = MM1QueueSimulation(
            arrival_rate=0.9,
            service_rate=1.0,
            duration=5000,
            random_seed=42
        )
        sim_high.run()

        # Higher arrival rate should increase waiting time
        assert sim_high.avg_waiting_time > sim_low.avg_waiting_time


class TestResultsDisplay:
    """Test results display functionality"""

    def test_display_results_method_exists(self):
        """Test that display_results method exists"""
        sim = MM1QueueSimulation()
        assert hasattr(sim, 'display_results')
        assert callable(sim.display_results)

    def test_display_results_returns_string(self):
        """Test that display_results returns a string"""
        sim = MM1QueueSimulation(duration=10, random_seed=42)
        sim.run()
        result = sim.display_results()
        assert isinstance(result, str)

    def test_display_results_contains_key_statistics(self):
        """Test that display contains all key statistics"""
        sim = MM1QueueSimulation(duration=100, random_seed=42)
        sim.run()
        result = sim.display_results()

        assert "Total Arrivals" in result or "arrivals" in result.lower()
        assert "Total Served" in result or "served" in result.lower()
        assert "waiting" in result.lower()
        assert "queue" in result.lower()
        assert "utilization" in result.lower()

    def test_display_results_includes_parameters(self):
        """Test that display includes simulation parameters"""
        sim = MM1QueueSimulation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=480,
            random_seed=42
        )
        sim.run()
        result = sim.display_results()

        # Should show lambda and mu
        assert "0.8" in result or "λ" in result
        assert "1.0" in result or "μ" in result
