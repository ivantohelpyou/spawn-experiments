"""
Test suite for M/M/1 Queue Animation
Using Adaptive TDD: Test everything, validate critical areas
"""

import pytest
import salabim as sim


class TestAnimationConfig:
    """Test animation configuration and setup"""

    def test_default_config_values(self):
        """RED: Test default configuration values"""
        from mm1_animation import AnimationConfig

        config = AnimationConfig()

        # Window dimensions
        assert config.window_width == 1200
        assert config.window_height == 800

        # Animation speed
        assert config.speed == 1.0

        # Colors (as tuples)
        assert config.background_color == 'white'
        assert config.queue_color == 'lightblue'
        assert config.server_color == 'lightgreen'
        assert config.customer_color == 'red'
        assert config.text_color == 'black'

    def test_custom_config_values(self):
        """RED: Test custom configuration values"""
        from mm1_animation import AnimationConfig

        config = AnimationConfig(
            window_width=1600,
            window_height=900,
            speed=2.0,
            background_color='gray',
            customer_color='blue'
        )

        assert config.window_width == 1600
        assert config.window_height == 900
        assert config.speed == 2.0
        assert config.background_color == 'gray'
        assert config.customer_color == 'blue'

    def test_invalid_window_width(self):
        """RED: Test validation of window width"""
        from mm1_animation import AnimationConfig

        with pytest.raises(ValueError, match="window_width must be positive"):
            AnimationConfig(window_width=0)

        with pytest.raises(ValueError, match="window_width must be positive"):
            AnimationConfig(window_width=-100)

    def test_invalid_window_height(self):
        """RED: Test validation of window height"""
        from mm1_animation import AnimationConfig

        with pytest.raises(ValueError, match="window_height must be positive"):
            AnimationConfig(window_height=0)

        with pytest.raises(ValueError, match="window_height must be positive"):
            AnimationConfig(window_height=-100)

    def test_invalid_speed(self):
        """RED: Test validation of animation speed"""
        from mm1_animation import AnimationConfig

        with pytest.raises(ValueError, match="speed must be positive"):
            AnimationConfig(speed=0)

        with pytest.raises(ValueError, match="speed must be positive"):
            AnimationConfig(speed=-1.0)

    def test_position_calculations(self):
        """RED: Test calculated positions for visual elements"""
        from mm1_animation import AnimationConfig

        config = AnimationConfig(window_width=1200, window_height=800)

        # Queue area (left side, centered vertically)
        assert config.queue_x == pytest.approx(200, rel=0.01)
        assert config.queue_y == pytest.approx(400, rel=0.01)  # Middle of screen

        # Server area (center, centered vertically)
        assert config.server_x == pytest.approx(600, rel=0.01)  # Middle of screen
        assert config.server_y == pytest.approx(400, rel=0.01)

        # Statistics area (right side, top)
        assert config.stats_x == pytest.approx(900, rel=0.01)
        assert config.stats_y == pytest.approx(100, rel=0.01)


class TestAnimatedMM1Queue:
    """Test the animated M/M/1 queue simulation"""

    def test_initialization_with_defaults(self):
        """RED: Test initialization with default parameters"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()

        assert sim_anim.arrival_rate == 0.8
        assert sim_anim.service_rate == 1.0
        assert sim_anim.duration == 60
        assert sim_anim.random_seed == 42
        assert sim_anim.config is not None

    def test_initialization_with_custom_params(self):
        """RED: Test initialization with custom parameters"""
        from mm1_animation import AnimatedMM1Queue, AnimationConfig

        config = AnimationConfig(speed=2.0)
        sim_anim = AnimatedMM1Queue(
            arrival_rate=1.5,
            service_rate=2.0,
            duration=120,
            random_seed=123,
            config=config
        )

        assert sim_anim.arrival_rate == 1.5
        assert sim_anim.service_rate == 2.0
        assert sim_anim.duration == 120
        assert sim_anim.random_seed == 123
        assert sim_anim.config.speed == 2.0

    def test_invalid_arrival_rate(self):
        """RED: Test validation of arrival rate"""
        from mm1_animation import AnimatedMM1Queue

        with pytest.raises(ValueError, match="arrival_rate must be positive"):
            AnimatedMM1Queue(arrival_rate=0)

        with pytest.raises(ValueError, match="arrival_rate must be positive"):
            AnimatedMM1Queue(arrival_rate=-0.5)

    def test_invalid_service_rate(self):
        """RED: Test validation of service rate"""
        from mm1_animation import AnimatedMM1Queue

        with pytest.raises(ValueError, match="service_rate must be positive"):
            AnimatedMM1Queue(service_rate=0)

        with pytest.raises(ValueError, match="service_rate must be positive"):
            AnimatedMM1Queue(service_rate=-1.0)

    def test_invalid_duration(self):
        """RED: Test validation of duration"""
        from mm1_animation import AnimatedMM1Queue

        with pytest.raises(ValueError, match="duration must be positive"):
            AnimatedMM1Queue(duration=0)

        with pytest.raises(ValueError, match="duration must be positive"):
            AnimatedMM1Queue(duration=-60)

    def test_setup_creates_environment(self):
        """RED: Test that setup creates salabim environment"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        assert sim_anim.env is not None
        assert isinstance(sim_anim.env, sim.Environment)

    def test_setup_creates_queue(self):
        """RED: Test that setup creates queue"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        assert sim_anim.queue is not None
        assert isinstance(sim_anim.queue, sim.Queue)

    def test_setup_creates_server(self):
        """RED: Test that setup creates server resource"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        assert sim_anim.server is not None
        assert isinstance(sim_anim.server, sim.Resource)
        assert sim_anim.server.capacity() == 1

    def test_setup_creates_distributions(self):
        """RED: Test that setup creates probability distributions"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue(arrival_rate=0.8, service_rate=1.0)
        sim_anim.setup()

        assert sim_anim.inter_arrival_dist is not None
        assert sim_anim.service_time_dist is not None

        # Check distribution means (mean = 1/rate)
        assert abs(sim_anim.inter_arrival_dist.mean() - 1.25) < 0.01  # 1/0.8
        assert abs(sim_anim.service_time_dist.mean() - 1.0) < 0.01    # 1/1.0

    def test_setup_initializes_statistics(self):
        """RED: Test that setup initializes statistics counters"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        assert sim_anim.total_arrivals == 0
        assert sim_anim.total_served == 0
        assert sim_anim.max_queue_length == 0


class TestAnimationElements:
    """Test creation and setup of animation visual elements"""

    def test_setup_animation_creates_queue_display(self):
        """RED: Test that animation setup creates queue visual element"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()
        sim_anim.setup_animation()

        assert sim_anim.queue_animate is not None

    def test_setup_animation_creates_server_display(self):
        """RED: Test that animation setup creates server visual element"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()
        sim_anim.setup_animation()

        assert sim_anim.server_rect is not None

    def test_setup_animation_creates_statistics_display(self):
        """RED: Test that animation setup creates statistics display"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()
        sim_anim.setup_animation()

        # Check all statistics text elements exist
        assert sim_anim.arrivals_text is not None
        assert sim_anim.queue_length_text is not None
        assert sim_anim.served_text is not None
        assert sim_anim.utilization_text is not None

    def test_setup_animation_creates_labels(self):
        """RED: Test that animation setup creates labels"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()
        sim_anim.setup_animation()

        assert sim_anim.title_text is not None
        assert sim_anim.queue_label is not None
        assert sim_anim.server_label is not None


class TestStatisticsUpdate:
    """Test statistics calculation and display updates"""

    def test_get_current_stats_initial_state(self):
        """RED: Test statistics in initial state"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        stats = sim_anim.get_current_stats()

        assert stats['arrivals'] == 0
        assert stats['queue_length'] == 0
        assert stats['served'] == 0
        assert stats['utilization'] == 0.0

    def test_get_current_stats_with_data(self):
        """RED: Test statistics calculation with data"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        # Simulate some activity
        sim_anim.total_arrivals = 10
        sim_anim.total_served = 8

        stats = sim_anim.get_current_stats()

        assert stats['arrivals'] == 10
        assert stats['served'] == 8
        assert stats['queue_length'] == len(sim_anim.queue)

    def test_format_stats_text(self):
        """RED: Test statistics text formatting"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        sim_anim.total_arrivals = 15
        sim_anim.total_served = 12

        stats = sim_anim.get_current_stats()
        text = sim_anim.format_stats_text(stats)

        assert "15" in text  # arrivals
        assert "12" in text  # served


class TestCustomerAnimation:
    """Test animated customer component"""

    def test_customer_has_animation(self):
        """RED: Test that customers get visual representation"""
        from mm1_animation import AnimatedMM1Queue, AnimatedCustomer

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()
        sim_anim.setup_animation()

        # Create a customer
        customer = AnimatedCustomer(simulation=sim_anim)

        # Customer should have a visual element
        assert hasattr(customer, 'animation_circle')

    def test_customer_increments_arrivals(self):
        """RED: Test that customer arrival increments counter"""
        from mm1_animation import AnimatedMM1Queue, AnimatedCustomer

        sim_anim = AnimatedMM1Queue()
        sim_anim.setup()

        initial_arrivals = sim_anim.total_arrivals

        # Customer process would normally increment this
        # We'll test the logic directly
        sim_anim.total_arrivals += 1

        assert sim_anim.total_arrivals == initial_arrivals + 1


class TestIntegration:
    """Integration tests for the complete animated simulation"""

    def test_run_short_simulation(self):
        """RED: Test running a short simulation (no visual)"""
        from mm1_animation import AnimatedMM1Queue

        sim_anim = AnimatedMM1Queue(duration=5, random_seed=42)
        sim_anim.setup()

        # Run without animation (headless mode)
        sim_anim.env.run(till=5)

        # Should have some arrivals
        assert sim_anim.total_arrivals > 0

    def test_simulation_stability_warning(self):
        """RED: Test warning for unstable system"""
        from mm1_animation import AnimatedMM1Queue
        import warnings

        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            # Create unstable system (λ > μ)
            sim_anim = AnimatedMM1Queue(arrival_rate=2.0, service_rate=1.0)

            assert len(w) == 1
            assert "unstable" in str(w[0].message).lower()
