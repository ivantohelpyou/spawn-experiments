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
