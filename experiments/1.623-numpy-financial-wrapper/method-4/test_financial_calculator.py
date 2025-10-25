"""
Strategic tests for FinancialCalculator using Adaptive TDD (Method 4).

TESTING STRATEGY:
- HIGH RISK: IRR convergence, input validation, zero/extreme rates (extensive tests)
- MEDIUM RISK: Edge cases, boundary conditions (selective tests)
- LOW RISK: Basic formula correctness (minimal tests - trust numpy-financial)

This approach provides optimal test coverage with minimal redundancy.
"""

import pytest
import numpy as np
from financial_calculator import FinancialCalculator


class TestHighRiskIRRConvergence:
    """HIGH RISK: IRR convergence issues can cause failures."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    def test_irr_no_solution_all_positive(self):
        """IRR undefined when all cashflows are positive (no sign change)."""
        with pytest.raises(ValueError, match="IRR cannot be calculated"):
            self.calc.irr([100, 200, 300])

    def test_irr_no_solution_all_negative(self):
        """IRR undefined when all cashflows are negative (no sign change)."""
        with pytest.raises(ValueError, match="IRR cannot be calculated"):
            self.calc.irr([-100, -200, -300])

    def test_irr_convergence_failure_extreme_values(self):
        """IRR may fail to converge with extreme cashflow values."""
        # This should either return a value or raise a clear error
        # Testing that it doesn't crash silently
        extreme_cashflows = [-1e10, 1e9, 1e9, 1e9]
        try:
            result = self.calc.irr(extreme_cashflows)
            assert isinstance(result, (float, np.floating))
        except ValueError as e:
            assert "IRR" in str(e) or "cannot be calculated" in str(e).lower()

    def test_irr_valid_converges(self):
        """IRR should converge for valid cashflows with sign changes."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.irr(cashflows)
        assert 0.077 < result < 0.079  # ~7.79%

    def test_irr_multiple_sign_changes(self):
        """IRR with multiple sign changes (multiple solutions possible)."""
        # This tests robustness - numpy-financial should handle or fail gracefully
        cashflows = [-1000, 500, 500, -200, 400]
        try:
            result = self.calc.irr(cashflows)
            assert isinstance(result, (float, np.floating))
        except ValueError:
            pass  # Acceptable if no unique solution exists


class TestHighRiskInputValidation:
    """HIGH RISK: Invalid inputs can cause crashes or incorrect results."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    # NPV validation
    def test_npv_none_cashflows(self):
        with pytest.raises(ValueError, match="cashflows.*None"):
            self.calc.npv(rate=0.08, cashflows=None)

    def test_npv_empty_cashflows(self):
        with pytest.raises(ValueError, match="cashflows.*empty"):
            self.calc.npv(rate=0.08, cashflows=[])

    def test_npv_none_rate(self):
        with pytest.raises(ValueError, match="rate.*None"):
            self.calc.npv(rate=None, cashflows=[-100, 50, 50])

    def test_npv_non_numeric_cashflows(self):
        with pytest.raises(TypeError):
            self.calc.npv(rate=0.08, cashflows=[-100, "abc", 50])

    # IRR validation
    def test_irr_none_cashflows(self):
        with pytest.raises(ValueError, match="cashflows.*None"):
            self.calc.irr(cashflows=None)

    def test_irr_empty_cashflows(self):
        with pytest.raises(ValueError, match="cashflows.*empty"):
            self.calc.irr(cashflows=[])

    def test_irr_insufficient_cashflows(self):
        with pytest.raises(ValueError, match="at least 2"):
            self.calc.irr(cashflows=[-1000])

    # MIRR validation
    def test_mirr_none_rates(self):
        with pytest.raises(ValueError, match="finance_rate.*None"):
            self.calc.mirr(cashflows=[-100, 50, 50], finance_rate=None, reinvest_rate=0.10)

        with pytest.raises(ValueError, match="reinvest_rate.*None"):
            self.calc.mirr(cashflows=[-100, 50, 50], finance_rate=0.10, reinvest_rate=None)

    # PMT/FV/PV validation
    def test_pmt_none_required_params(self):
        with pytest.raises(ValueError, match="rate.*None"):
            self.calc.pmt(rate=None, nper=12, pv=1000)

        with pytest.raises(ValueError, match="nper.*None"):
            self.calc.pmt(rate=0.05, nper=None, pv=1000)

        with pytest.raises(ValueError, match="pv.*None"):
            self.calc.pmt(rate=0.05, nper=12, pv=None)

    def test_pmt_invalid_nper(self):
        with pytest.raises(ValueError, match="nper.*at least 1"):
            self.calc.pmt(rate=0.05, nper=0, pv=1000)

        with pytest.raises(ValueError, match="nper.*at least 1"):
            self.calc.pmt(rate=0.05, nper=-5, pv=1000)

    def test_pmt_invalid_when(self):
        with pytest.raises(ValueError, match="when.*end.*begin"):
            self.calc.pmt(rate=0.05, nper=12, pv=1000, when='middle')

    # NPER validation
    def test_nper_none_required_params(self):
        with pytest.raises(ValueError, match="rate.*None"):
            self.calc.nper(rate=None, pmt=-100, pv=1000)

        with pytest.raises(ValueError, match="pmt.*None"):
            self.calc.nper(rate=0.05, pmt=None, pv=1000)

        with pytest.raises(ValueError, match="pv.*None"):
            self.calc.nper(rate=0.05, pmt=-100, pv=None)

    # RATE validation
    def test_rate_none_required_params(self):
        with pytest.raises(ValueError, match="nper.*None"):
            self.calc.rate(nper=None, pmt=-100, pv=1000)

        with pytest.raises(ValueError, match="pmt.*None"):
            self.calc.rate(nper=12, pmt=None, pv=1000)

        with pytest.raises(ValueError, match="pv.*None"):
            self.calc.rate(nper=12, pmt=-100, pv=None)

    def test_rate_invalid_nper(self):
        with pytest.raises(ValueError, match="nper.*at least 1"):
            self.calc.rate(nper=0, pmt=-100, pv=1000)


class TestHighRiskZeroAndExtremeRates:
    """HIGH RISK: Zero and extreme rates can cause division by zero or overflow."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    def test_npv_zero_rate(self):
        """NPV at zero rate should be simple sum."""
        result = self.calc.npv(rate=0.0, cashflows=[-100, 50, 50, 50])
        assert abs(result - 50.0) < 0.01

    def test_pmt_zero_rate(self):
        """PMT at zero rate should work (simple division)."""
        result = self.calc.pmt(rate=0.0, nper=12, pv=1200)
        assert abs(result - (-100.0)) < 0.01

    def test_fv_zero_rate(self):
        """FV at zero rate should be simple sum."""
        result = self.calc.fv(rate=0.0, nper=10, pmt=-100, pv=0)
        assert abs(result - 1000.0) < 0.01

    def test_pv_zero_rate(self):
        """PV at zero rate should be simple sum."""
        result = self.calc.pv(rate=0.0, nper=10, pmt=-100, fv=0)
        assert abs(result - 1000.0) < 0.01

    def test_npv_very_high_rate(self):
        """NPV at very high rate should approach first cashflow."""
        result = self.calc.npv(rate=10.0, cashflows=[-100, 50, 50, 50])
        # At 1000% rate, future cashflows are near worthless
        assert -100 < result < -90

    def test_npv_negative_rate(self):
        """NPV should handle negative rates (deflation scenario)."""
        result = self.calc.npv(rate=-0.02, cashflows=[-100, 50, 50, 50])
        assert isinstance(result, (float, np.floating))


class TestMediumRiskEdgeCases:
    """MEDIUM RISK: Edge cases that should work but need verification."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    def test_npv_single_cashflow(self):
        """NPV with single cashflow should return that value."""
        result = self.calc.npv(rate=0.08, cashflows=[-1000])
        assert abs(result - (-1000)) < 0.01

    def test_irr_two_cashflows(self):
        """IRR with minimum valid cashflows (2 values)."""
        result = self.calc.irr([-100, 110])
        assert abs(result - 0.10) < 0.01  # 10% return

    def test_mirr_mixed_cashflows(self):
        """MIRR with standard mixed cashflows."""
        result = self.calc.mirr(
            cashflows=[-1000, 300, 300, 300, 300],
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        assert 0.09 < result < 0.10  # ~9.43%

    def test_pmt_with_fv(self):
        """PMT with both pv and fv (balloon payment scenario)."""
        result = self.calc.pmt(rate=0.05/12, nper=60, pv=20000, fv=-5000)
        assert result < 0  # Payment is cash out
        assert -400 < result < -300  # Reasonable payment

    def test_fv_with_pv(self):
        """FV with both pv and pmt (investment growth)."""
        result = self.calc.fv(rate=0.07, nper=10, pmt=-100, pv=-1000)
        assert result > 0
        assert 3000 < result < 3500  # ~3348.80

    def test_pv_with_fv(self):
        """PV with both fv and pmt."""
        result = self.calc.pv(rate=0.05, nper=10, pmt=-100, fv=1000)
        assert result > 0

    def test_pmt_when_begin(self):
        """PMT with payments at beginning of period."""
        pmt_end = self.calc.pmt(rate=0.05/12, nper=360, pv=200000, when='end')
        pmt_begin = self.calc.pmt(rate=0.05/12, nper=360, pv=200000, when='begin')
        # Begin payments should be slightly less
        assert pmt_begin > pmt_end  # Both negative, so begin is "greater"

    def test_fv_when_begin(self):
        """FV with payments at beginning of period."""
        fv_end = self.calc.fv(rate=0.07, nper=10, pmt=-100, when='end')
        fv_begin = self.calc.fv(rate=0.07, nper=10, pmt=-100, when='begin')
        # Begin payments should grow more
        assert fv_begin > fv_end

    def test_nper_calculation(self):
        """NPER should calculate periods correctly."""
        result = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000, fv=0)
        assert 20 < result < 22  # ~21.54 months

    def test_rate_calculation(self):
        """RATE should calculate interest rate correctly."""
        result = self.calc.rate(nper=12, pmt=-100, pv=1200, fv=0)
        # This is approximately break-even (rate near 0)
        assert abs(result) < 0.001


class TestLowRiskBasicCorrectness:
    """LOW RISK: Basic functionality - trust numpy-financial, minimal tests."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    def test_npv_basic(self):
        """NPV basic calculation from spec."""
        result = self.calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
        assert abs(result - 49.21) < 0.5

    def test_irr_basic(self):
        """IRR basic calculation from spec."""
        result = self.calc.irr(cashflows=[-100, 60, 60, 60])
        assert abs(result - 0.3613) < 0.01

    def test_pmt_mortgage(self):
        """PMT mortgage calculation from spec."""
        result = self.calc.pmt(rate=0.05/12, nper=360, pv=200000)
        assert abs(result - (-1073.64)) < 1.0

    def test_fv_annuity(self):
        """FV annuity calculation from spec."""
        result = self.calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
        assert abs(result - 13816.45) < 10.0

    def test_pv_annuity(self):
        """PV annuity calculation from spec."""
        result = self.calc.pv(rate=0.05, nper=10, pmt=-100)
        assert abs(result - 772.17) < 1.0


class TestInputTypeFlexibility:
    """MEDIUM RISK: Verify flexible input types work correctly."""

    def setup_method(self):
        self.calc = FinancialCalculator()

    def test_npv_accepts_list(self):
        """NPV should accept Python list."""
        result = self.calc.npv(rate=0.08, cashflows=[-100, 50, 50, 50])
        assert isinstance(result, (float, np.floating))

    def test_npv_accepts_tuple(self):
        """NPV should accept Python tuple."""
        result = self.calc.npv(rate=0.08, cashflows=(-100, 50, 50, 50))
        assert isinstance(result, (float, np.floating))

    def test_npv_accepts_numpy_array(self):
        """NPV should accept numpy array."""
        result = self.calc.npv(rate=0.08, cashflows=np.array([-100, 50, 50, 50]))
        assert isinstance(result, (float, np.floating))

    def test_irr_accepts_list(self):
        """IRR should accept Python list."""
        result = self.calc.irr(cashflows=[-100, 50, 50, 50])
        assert isinstance(result, (float, np.floating))

    def test_pmt_accepts_integer_nper(self):
        """PMT should accept integer nper."""
        result = self.calc.pmt(rate=0.05, nper=12, pv=1000)
        assert isinstance(result, (float, np.floating))

    def test_pmt_accepts_float_nper(self):
        """PMT should accept float nper."""
        result = self.calc.pmt(rate=0.05, nper=12.0, pv=1000)
        assert isinstance(result, (float, np.floating))
