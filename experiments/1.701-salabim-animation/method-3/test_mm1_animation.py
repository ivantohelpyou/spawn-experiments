"""
Tests for M/M/1 Queue Animation using TDD approach.

Testing strategy for visual/animation code:
1. Test that animation objects are created with correct types
2. Test that configuration parameters are properly set
3. Test the simulation logic independently of visual rendering
4. Use mock/spy patterns to verify animation methods are called
5. Manual visual validation for appearance (not automated)
"""
import pytest
import salabim as sim
from mm1_animation import MM1QueueAnimation


class TestAnimationEnvironmentInitialization:
    """Test that the animation environment is properly initialized."""

    def test_creates_environment_with_animation_enabled(self):
        """Test that salabim environment is created with animation enabled."""
        animation = MM1QueueAnimation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=60,
            seed=42
        )

        assert animation.env is not None
        assert isinstance(animation.env, sim.Environment)

    def test_stores_simulation_parameters(self):
        """Test that simulation parameters are stored correctly."""
        animation = MM1QueueAnimation(
            arrival_rate=0.9,
            service_rate=1.2,
            duration=120,
            seed=99
        )

        assert animation.arrival_rate == 0.9
        assert animation.service_rate == 1.2
        assert animation.duration == 120
        assert animation.seed == 99

    def test_calculates_utilization_factor(self):
        """Test that utilization factor (rho) is calculated correctly."""
        animation = MM1QueueAnimation(
            arrival_rate=0.8,
            service_rate=1.0
        )

        assert animation.rho == pytest.approx(0.8, rel=1e-6)

    def test_creates_server_resource(self):
        """Test that server resource is created with capacity 1."""
        animation = MM1QueueAnimation()

        assert animation.server is not None
        assert isinstance(animation.server, sim.Resource)
        assert animation.server.capacity() == 1
