"""
Tests for M/M/1 Queue Animation using TDD approach.

Testing strategy for visual/animation code:
1. Test that animation objects are created with correct types
2. Test that configuration parameters are properly set
3. Test the simulation logic independently of visual rendering
4. Test that animation setup methods are called
5. Manual visual validation for appearance (not automated)
"""
import pytest
import salabim as sim
from mm1_animation import MM1QueueAnimation


class TestAnimationEnvironmentInitialization:
    """Test that the animation environment is properly initialized."""

    def test_creates_environment_with_animation_enabled(self):
        """Test that salabim environment is created."""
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

    def test_initializes_statistics(self):
        """Test that statistics dictionary is initialized."""
        animation = MM1QueueAnimation()

        assert hasattr(animation, 'stats')
        assert 'total_arrivals' in animation.stats
        assert 'total_served' in animation.stats
        assert animation.stats['total_arrivals'] == 0
        assert animation.stats['total_served'] == 0


class TestAnimationSetup:
    """Test animation components are properly set up."""

    def test_has_setup_animation_method(self):
        """Test that setup_animation method exists."""
        animation = MM1QueueAnimation()
        assert hasattr(animation, 'setup_animation')
        assert callable(animation.setup_animation)

    def test_setup_animation_creates_queue_display(self):
        """Test that setup_animation creates AnimateQueue for queue display."""
        animation = MM1QueueAnimation()
        animation.setup_animation()

        assert hasattr(animation, 'queue_display')
        assert animation.queue_display is not None

    def test_setup_animation_creates_statistics_displays(self):
        """Test that setup_animation creates text displays for statistics."""
        animation = MM1QueueAnimation()
        animation.setup_animation()

        assert hasattr(animation, 'stat_displays')
        assert isinstance(animation.stat_displays, dict)


class TestSimulationRun:
    """Test that simulation runs and collects statistics."""

    def test_has_run_method(self):
        """Test that run method exists."""
        animation = MM1QueueAnimation()
        assert hasattr(animation, 'run')
        assert callable(animation.run)

    def test_run_completes_without_animation(self):
        """Test that run completes when animation is disabled."""
        animation = MM1QueueAnimation(duration=10, seed=42)
        results = animation.run(animate=False)

        assert results is not None
        assert 'total_arrivals' in results
        assert 'total_served' in results
        assert 'server_utilization' in results
        assert results['total_arrivals'] > 0

    def test_simulation_collects_statistics(self):
        """Test that simulation properly collects statistics."""
        animation = MM1QueueAnimation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=100,
            seed=42
        )
        results = animation.run(animate=False)

        assert results['total_arrivals'] > 50
        assert results['total_served'] > 50
        assert 0 < results['server_utilization'] < 1
        assert results['avg_queue_length'] >= 0

    def test_utilization_matches_theory(self):
        """Test that server utilization approximates theoretical value."""
        animation = MM1QueueAnimation(
            arrival_rate=0.8,
            service_rate=1.0,
            duration=500,
            seed=42
        )
        results = animation.run(animate=False)

        theoretical = 0.8
        observed = results['server_utilization']
        assert abs(observed - theoretical) / theoretical < 0.15  # Allow 15% deviation
