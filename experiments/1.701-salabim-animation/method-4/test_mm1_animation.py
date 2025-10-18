"""
Test suite for M/M/1 Queue Animation
Using Adaptive TDD: Test everything, validate critical areas
"""

import pytest
import salabim as sim


class TestAnimationConfig:
    """Test animation configuration and setup"""

    def test_default_config_values(self):
        """Test default configuration values"""
        from mm1_animation import AnimationConfig

        config = AnimationConfig()

        # Window dimensions
        assert config.window_width == 1200
        assert config.window_height == 800

        # Animation speed
        assert config.speed == 1.0

        # Colors
        assert config.background_color == 'white'
        assert config.queue_color == 'lightblue'
        assert config.server_color == 'lightgreen'
        assert config.customer_color == 'red'
        assert config.text_color == 'black'

    def test_position_calculations(self):
        """Test calculated positions for visual elements"""
        from mm1_animation import AnimationConfig

        config = AnimationConfig(window_width=1200, window_height=800)

        # Queue area (left side, centered vertically)
        assert config.queue_x == pytest.approx(200, rel=0.01)
        assert config.queue_y == pytest.approx(400, rel=0.01)

        # Server area (center, centered vertically)
        assert config.server_x == pytest.approx(600, rel=0.01)
        assert config.server_y == pytest.approx(400, rel=0.01)

        # Statistics area (right side, top)
        assert config.stats_x == pytest.approx(900, rel=0.01)
        assert config.stats_y == pytest.approx(100, rel=0.01)


class TestAnimatedMM1Queue:
    """Test the animated M/M/1 queue simulation"""

    def test_initialization_with_defaults(self):
        """Test initialization with default parameters"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()

        assert sim_anim.arrival_rate == 0.8
        assert sim_anim.service_rate == 1.0
        assert sim_anim.duration == 60
        assert sim_anim.random_seed == 42

    def test_setup_creates_environment(self):
        """Test that setup creates salabim environment"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        assert sim_anim.env is not None
        assert isinstance(sim_anim.env, sim.Environment)

    def test_run_headless_simulation(self):
        """Test running a short headless simulation"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue(duration=5, random_seed=42)
        sim_anim.run(animate=False)

        # Should have some arrivals
        assert sim_anim.total_arrivals > 0
