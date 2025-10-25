"""
Comprehensive test suite for FinancialCalculator (Pure TDD - Method 3)
Tests written FIRST before implementation.
"""

import pytest
import numpy as np
from financial_calculator import FinancialCalculator


class TestFinancialCalculatorInit:
    """Test FinancialCalculator initialization."""

    def test_init_creates_instance(self):
        """Test that FinancialCalculator can be instantiated."""
        calc = FinancialCalculator()
        assert calc is not None
        assert isinstance(calc, FinancialCalculator)


class TestNPV:
    """Test Net Present Value calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_npv_basic_calculation(self):
        """Test basic NPV calculation with standard cashflows."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.npv(rate=0.08, cashflows=cashflows)
        # Expected NPV ≈ -6.36 (numpy-financial treats first value as t=0)
        assert pytest.approx(result, rel=0.1) == -6.36

    def test_npv_with_list_input(self):
        """Test NPV accepts list input."""
        result = self.calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
        # Expected NPV ≈ 49.21
        assert pytest.approx(result, rel=0.01) == 49.21

    def test_npv_with_tuple_input(self):
        """Test NPV accepts tuple input."""
        result = self.calc.npv(rate=0.10, cashflows=(-100, 60, 60, 60))
        assert pytest.approx(result, rel=0.01) == 49.21

    def test_npv_with_numpy_array(self):
        """Test NPV accepts numpy array input."""
        cashflows = np.array([-100, 60, 60, 60])
        result = self.calc.npv(rate=0.10, cashflows=cashflows)
        assert pytest.approx(result, rel=0.01) == 49.21

    def test_npv_zero_rate(self):
        """Test NPV with zero interest rate."""
        cashflows = [-100, 50, 50, 50]
        result = self.calc.npv(rate=0.0, cashflows=cashflows)
        # At 0% rate, NPV is sum of cashflows
        assert pytest.approx(result, rel=0.01) == 50.0

    def test_npv_negative_result(self):
        """Test NPV can return negative values."""
        cashflows = [-1000, 100, 100, 100]
        result = self.calc.npv(rate=0.10, cashflows=cashflows)
        assert result < 0

    def test_npv_empty_cashflows_raises_error(self):
        """Test NPV raises ValueError for empty cashflows."""
        with pytest.raises(ValueError, match="cashflows"):
            self.calc.npv(rate=0.08, cashflows=[])

    def test_npv_none_cashflows_raises_error(self):
        """Test NPV raises ValueError for None cashflows."""
        with pytest.raises(ValueError, match="cashflows"):
            self.calc.npv(rate=0.08, cashflows=None)

    def test_npv_none_rate_raises_error(self):
        """Test NPV raises ValueError for None rate."""
        with pytest.raises(ValueError, match="rate"):
            self.calc.npv(rate=None, cashflows=[100, 200])

    def test_npv_non_numeric_cashflows_raises_error(self):
        """Test NPV raises TypeError for non-numeric cashflows."""
        with pytest.raises(TypeError):
            self.calc.npv(rate=0.08, cashflows=[100, "invalid", 200])


class TestIRR:
    """Test Internal Rate of Return calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_irr_basic_calculation(self):
        """Test basic IRR calculation."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.irr(cashflows=cashflows)
        # Expected IRR ≈ 0.0779 (7.79%)
        assert pytest.approx(result, rel=0.01) == 0.0779

    def test_irr_high_return(self):
        """Test IRR with high return scenario."""
        cashflows = [-100, 60, 60, 60]
        result = self.calc.irr(cashflows=cashflows)
        # Expected IRR ≈ 0.3613 (36.13%)
        assert pytest.approx(result, rel=0.01) == 0.3613

    def test_irr_with_tuple_input(self):
        """Test IRR accepts tuple input."""
        result = self.calc.irr(cashflows=(-100, 60, 60, 60))
        assert pytest.approx(result, rel=0.01) == 0.3613

    def test_irr_with_numpy_array(self):
        """Test IRR accepts numpy array input."""
        cashflows = np.array([-100, 60, 60, 60])
        result = self.calc.irr(cashflows=cashflows)
        assert pytest.approx(result, rel=0.01) == 0.3613

    def test_irr_empty_cashflows_raises_error(self):
        """Test IRR raises ValueError for empty cashflows."""
        with pytest.raises(ValueError, match="cashflows"):
            self.calc.irr(cashflows=[])

    def test_irr_none_cashflows_raises_error(self):
        """Test IRR raises ValueError for None cashflows."""
        with pytest.raises(ValueError, match="cashflows"):
            self.calc.irr(cashflows=None)

    def test_irr_single_value_raises_error(self):
        """Test IRR raises ValueError for single cashflow."""
        with pytest.raises(ValueError, match="at least 2"):
            self.calc.irr(cashflows=[-1000])

    def test_irr_all_positive_raises_error(self):
        """Test IRR raises ValueError when no sign change."""
        with pytest.raises(ValueError, match="cannot be calculated"):
            self.calc.irr(cashflows=[100, 200, 300])

    def test_irr_all_negative_raises_error(self):
        """Test IRR raises ValueError when all negative."""
        with pytest.raises(ValueError, match="cannot be calculated"):
            self.calc.irr(cashflows=[-100, -200, -300])

    def test_irr_non_numeric_cashflows_raises_error(self):
        """Test IRR raises TypeError for non-numeric cashflows."""
        with pytest.raises(TypeError):
            self.calc.irr(cashflows=[-100, "invalid", 200])


class TestMIRR:
    """Test Modified Internal Rate of Return calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_mirr_basic_calculation(self):
        """Test basic MIRR calculation."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.mirr(
            cashflows=cashflows,
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        # Expected MIRR ≈ 0.0943 (9.43%)
        assert pytest.approx(result, rel=0.01) == 0.0943

    def test_mirr_with_different_rates(self):
        """Test MIRR with equal finance and reinvest rates."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.mirr(
            cashflows=cashflows,
            finance_rate=0.08,
            reinvest_rate=0.08
        )
        # When rates are equal, MIRR should be close to IRR
        irr_result = self.calc.irr(cashflows=cashflows)
        assert pytest.approx(result, rel=0.05) == irr_result

    def test_mirr_with_tuple_input(self):
        """Test MIRR accepts tuple input."""
        result = self.calc.mirr(
            cashflows=(-1000, 300, 300, 300, 300),
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        assert pytest.approx(result, rel=0.01) == 0.0943

    def test_mirr_empty_cashflows_raises_error(self):
        """Test MIRR raises ValueError for empty cashflows."""
        with pytest.raises(ValueError, match="cashflows"):
            self.calc.mirr(cashflows=[], finance_rate=0.10, reinvest_rate=0.12)

    def test_mirr_none_finance_rate_raises_error(self):
        """Test MIRR raises ValueError for None finance_rate."""
        with pytest.raises(ValueError, match="finance_rate"):
            self.calc.mirr(
                cashflows=[-1000, 300, 300],
                finance_rate=None,
                reinvest_rate=0.12
            )

    def test_mirr_none_reinvest_rate_raises_error(self):
        """Test MIRR raises ValueError for None reinvest_rate."""
        with pytest.raises(ValueError, match="reinvest_rate"):
            self.calc.mirr(
                cashflows=[-1000, 300, 300],
                finance_rate=0.10,
                reinvest_rate=None
            )


class TestPMT:
    """Test Payment calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_pmt_mortgage_calculation(self):
        """Test PMT for mortgage scenario."""
        # $200,000 mortgage at 5% for 30 years
        result = self.calc.pmt(rate=0.05/12, nper=360, pv=200000)
        # Expected PMT ≈ -1073.64
        assert pytest.approx(result, rel=0.01) == -1073.64

    def test_pmt_with_future_value(self):
        """Test PMT with non-zero future value."""
        result = self.calc.pmt(rate=0.05/12, nper=60, pv=10000, fv=5000)
        assert result < 0  # Payment should be negative

    def test_pmt_payment_at_beginning(self):
        """Test PMT with payments at beginning of period."""
        result_end = self.calc.pmt(rate=0.05/12, nper=60, pv=10000, when='end')
        result_begin = self.calc.pmt(rate=0.05/12, nper=60, pv=10000, when='begin')
        # Payment at beginning should be smaller (discounting)
        assert abs(result_begin) < abs(result_end)

    def test_pmt_zero_rate(self):
        """Test PMT with zero interest rate."""
        result = self.calc.pmt(rate=0.0, nper=12, pv=1200)
        # At 0% rate, payment is simply pv/nper
        assert pytest.approx(result, rel=0.01) == -100.0

    def test_pmt_none_rate_raises_error(self):
        """Test PMT raises ValueError for None rate."""
        with pytest.raises(ValueError, match="rate"):
            self.calc.pmt(rate=None, nper=60, pv=10000)

    def test_pmt_none_nper_raises_error(self):
        """Test PMT raises ValueError for None nper."""
        with pytest.raises(ValueError, match="nper"):
            self.calc.pmt(rate=0.05, nper=None, pv=10000)

    def test_pmt_none_pv_raises_error(self):
        """Test PMT raises ValueError for None pv."""
        with pytest.raises(ValueError, match="pv"):
            self.calc.pmt(rate=0.05, nper=60, pv=None)

    def test_pmt_negative_nper_raises_error(self):
        """Test PMT raises ValueError for negative nper."""
        with pytest.raises(ValueError, match="nper must be"):
            self.calc.pmt(rate=0.05, nper=-12, pv=10000)

    def test_pmt_zero_nper_raises_error(self):
        """Test PMT raises ValueError for zero nper."""
        with pytest.raises(ValueError, match="nper must be"):
            self.calc.pmt(rate=0.05, nper=0, pv=10000)

    def test_pmt_invalid_when_raises_error(self):
        """Test PMT raises ValueError for invalid when parameter."""
        with pytest.raises(ValueError, match="when must be"):
            self.calc.pmt(rate=0.05, nper=60, pv=10000, when='middle')


class TestFV:
    """Test Future Value calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_fv_investment_growth(self):
        """Test FV for investment growth scenario."""
        # $1000/year for 10 years at 7%
        result = self.calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
        # Expected FV ≈ 13816.45
        assert pytest.approx(result, rel=0.01) == 13816.45

    def test_fv_with_present_value(self):
        """Test FV with non-zero present value."""
        result = self.calc.fv(rate=0.05, nper=10, pmt=-100, pv=-1000)
        assert result > 0  # Future value should be positive

    def test_fv_payment_at_beginning(self):
        """Test FV with payments at beginning of period."""
        result_end = self.calc.fv(rate=0.07, nper=10, pmt=-1000, when='end')
        result_begin = self.calc.fv(rate=0.07, nper=10, pmt=-1000, when='begin')
        # Beginning payments accumulate more interest
        assert result_begin > result_end

    def test_fv_zero_rate(self):
        """Test FV with zero interest rate."""
        result = self.calc.fv(rate=0.0, nper=10, pmt=-100, pv=0)
        # At 0% rate, FV is simply pmt * nper
        assert pytest.approx(result, rel=0.01) == 1000.0

    def test_fv_none_rate_raises_error(self):
        """Test FV raises ValueError for None rate."""
        with pytest.raises(ValueError, match="rate"):
            self.calc.fv(rate=None, nper=10, pmt=-100)

    def test_fv_none_nper_raises_error(self):
        """Test FV raises ValueError for None nper."""
        with pytest.raises(ValueError, match="nper"):
            self.calc.fv(rate=0.05, nper=None, pmt=-100)

    def test_fv_none_pmt_raises_error(self):
        """Test FV raises ValueError for None pmt."""
        with pytest.raises(ValueError, match="pmt"):
            self.calc.fv(rate=0.05, nper=10, pmt=None)

    def test_fv_negative_nper_raises_error(self):
        """Test FV raises ValueError for negative nper."""
        with pytest.raises(ValueError, match="nper must be"):
            self.calc.fv(rate=0.05, nper=-10, pmt=-100)

    def test_fv_invalid_when_raises_error(self):
        """Test FV raises ValueError for invalid when parameter."""
        with pytest.raises(ValueError, match="when must be"):
            self.calc.fv(rate=0.05, nper=10, pmt=-100, when='invalid')


class TestPV:
    """Test Present Value calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_pv_annuity_calculation(self):
        """Test PV for annuity scenario."""
        # $100/year for 10 years at 5%
        result = self.calc.pv(rate=0.05, nper=10, pmt=-100)
        # Expected PV ≈ 772.17
        assert pytest.approx(result, rel=0.01) == 772.17

    def test_pv_with_future_value(self):
        """Test PV with non-zero future value."""
        result = self.calc.pv(rate=0.05, nper=10, pmt=-100, fv=-5000)
        assert result > 0  # Present value should be positive

    def test_pv_payment_at_beginning(self):
        """Test PV with payments at beginning of period."""
        result_end = self.calc.pv(rate=0.05, nper=10, pmt=-100, when='end')
        result_begin = self.calc.pv(rate=0.05, nper=10, pmt=-100, when='begin')
        # Beginning payments are worth more in present value
        assert result_begin > result_end

    def test_pv_zero_rate(self):
        """Test PV with zero interest rate."""
        result = self.calc.pv(rate=0.0, nper=10, pmt=-100)
        # At 0% rate, PV is simply pmt * nper
        assert pytest.approx(result, rel=0.01) == 1000.0

    def test_pv_none_rate_raises_error(self):
        """Test PV raises ValueError for None rate."""
        with pytest.raises(ValueError, match="rate"):
            self.calc.pv(rate=None, nper=10, pmt=-100)

    def test_pv_none_nper_raises_error(self):
        """Test PV raises ValueError for None nper."""
        with pytest.raises(ValueError, match="nper"):
            self.calc.pv(rate=0.05, nper=None, pmt=-100)

    def test_pv_none_pmt_raises_error(self):
        """Test PV raises ValueError for None pmt."""
        with pytest.raises(ValueError, match="pmt"):
            self.calc.pv(rate=0.05, nper=10, pmt=None)

    def test_pv_negative_nper_raises_error(self):
        """Test PV raises ValueError for negative nper."""
        with pytest.raises(ValueError, match="nper must be"):
            self.calc.pv(rate=0.05, nper=-10, pmt=-100)

    def test_pv_invalid_when_raises_error(self):
        """Test PV raises ValueError for invalid when parameter."""
        with pytest.raises(ValueError, match="when must be"):
            self.calc.pv(rate=0.05, nper=10, pmt=-100, when='invalid')


class TestNPER:
    """Test Number of Periods calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_nper_loan_payoff(self):
        """Test NPER for loan payoff scenario."""
        # $10,000 loan with $500/month payments at 5%
        result = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000)
        # Expected NPER ≈ 20.93 months
        assert pytest.approx(result, rel=0.01) == 20.93

    def test_nper_with_future_value(self):
        """Test NPER with non-zero future value."""
        result = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000, fv=-1000)
        assert result > 0

    def test_nper_payment_at_beginning(self):
        """Test NPER with payments at beginning of period."""
        result_end = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000, when='end')
        result_begin = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000, when='begin')
        # Beginning payments pay off loan faster
        assert result_begin < result_end

    def test_nper_zero_rate(self):
        """Test NPER with zero interest rate."""
        result = self.calc.nper(rate=0.0, pmt=-100, pv=1000)
        # At 0% rate, nper is -pv/pmt (negative because of sign convention)
        assert pytest.approx(result, rel=0.01) == -10.0

    def test_nper_none_rate_raises_error(self):
        """Test NPER raises ValueError for None rate."""
        with pytest.raises(ValueError, match="rate"):
            self.calc.nper(rate=None, pmt=-500, pv=10000)

    def test_nper_none_pmt_raises_error(self):
        """Test NPER raises ValueError for None pmt."""
        with pytest.raises(ValueError, match="pmt"):
            self.calc.nper(rate=0.05, pmt=None, pv=10000)

    def test_nper_none_pv_raises_error(self):
        """Test NPER raises ValueError for None pv."""
        with pytest.raises(ValueError, match="pv"):
            self.calc.nper(rate=0.05, pmt=-500, pv=None)

    def test_nper_invalid_when_raises_error(self):
        """Test NPER raises ValueError for invalid when parameter."""
        with pytest.raises(ValueError, match="when must be"):
            self.calc.nper(rate=0.05, pmt=-500, pv=10000, when='invalid')


class TestRATE:
    """Test Interest Rate calculations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_rate_basic_calculation(self):
        """Test RATE for basic scenario."""
        # 12 payments of $100 with PV of $1200 (approximately 0% rate)
        result = self.calc.rate(nper=12, pmt=-100, pv=1200)
        # Expected RATE ≈ 0.0
        assert pytest.approx(result, abs=0.01) == 0.0

    def test_rate_loan_scenario(self):
        """Test RATE for loan scenario."""
        # Known scenario: $10,000 loan, $200/month for 60 months
        result = self.calc.rate(nper=60, pmt=-200, pv=10000)
        assert result > 0  # Should be positive rate

    def test_rate_with_future_value(self):
        """Test RATE with non-zero future value."""
        result = self.calc.rate(nper=60, pmt=-200, pv=10000, fv=-1000)
        assert result > 0

    def test_rate_payment_at_beginning(self):
        """Test RATE with payments at beginning of period."""
        result_end = self.calc.rate(nper=60, pmt=-200, pv=10000, when='end')
        result_begin = self.calc.rate(nper=60, pmt=-200, pv=10000, when='begin')
        # Beginning payments mean higher effective rate (more interest needed)
        assert result_begin > result_end

    def test_rate_none_nper_raises_error(self):
        """Test RATE raises ValueError for None nper."""
        with pytest.raises(ValueError, match="nper"):
            self.calc.rate(nper=None, pmt=-200, pv=10000)

    def test_rate_none_pmt_raises_error(self):
        """Test RATE raises ValueError for None pmt."""
        with pytest.raises(ValueError, match="pmt"):
            self.calc.rate(nper=60, pmt=None, pv=10000)

    def test_rate_none_pv_raises_error(self):
        """Test RATE raises ValueError for None pv."""
        with pytest.raises(ValueError, match="pv"):
            self.calc.rate(nper=60, pmt=-200, pv=None)

    def test_rate_negative_nper_raises_error(self):
        """Test RATE raises ValueError for negative nper."""
        with pytest.raises(ValueError, match="nper must be"):
            self.calc.rate(nper=-60, pmt=-200, pv=10000)

    def test_rate_invalid_when_raises_error(self):
        """Test RATE raises ValueError for invalid when parameter."""
        with pytest.raises(ValueError, match="when must be"):
            self.calc.rate(nper=60, pmt=-200, pv=10000, when='invalid')


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def setup_method(self):
        """Set up test fixtures."""
        self.calc = FinancialCalculator()

    def test_very_large_cashflows(self):
        """Test NPV with very large cashflows."""
        cashflows = [-1000000, 300000, 300000, 300000, 300000]
        result = self.calc.npv(rate=0.08, cashflows=cashflows)
        # Result should be calculated correctly (may be negative)
        assert isinstance(result, (int, float))

    def test_very_small_rate(self):
        """Test calculations with very small rate."""
        result = self.calc.pmt(rate=0.0001, nper=12, pv=1000)
        assert result < 0

    def test_very_large_nper(self):
        """Test calculations with very large nper."""
        result = self.calc.fv(rate=0.01, nper=1000, pmt=-10)
        assert result > 0

    def test_negative_rate(self):
        """Test NPV with negative rate (deflation scenario)."""
        cashflows = [-1000, 300, 300, 300, 300]
        result = self.calc.npv(rate=-0.05, cashflows=cashflows)
        assert isinstance(result, (int, float))

    def test_mixed_sign_cashflows(self):
        """Test IRR with mixed positive and negative cashflows."""
        cashflows = [-1000, 500, -200, 800, 300]
        result = self.calc.irr(cashflows=cashflows)
        assert isinstance(result, (int, float))
