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
