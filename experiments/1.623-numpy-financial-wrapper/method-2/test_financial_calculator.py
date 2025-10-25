"""
Comprehensive tests for FinancialCalculator.

Test categories:
- Happy path tests (30%): Valid inputs with expected outputs
- Edge case tests (40%): Boundary values and special cases
- Error case tests (30%): Invalid inputs and error conditions
"""

import pytest
import numpy as np
from financial_calculator import FinancialCalculator


class TestNPV:
    """Tests for NPV (Net Present Value) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_npv(self):
        """Test basic NPV calculation."""
        npv = self.calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
        assert npv == pytest.approx(-6.36, rel=1e-2)

    def test_npv_different_rate(self):
        """Test NPV with different discount rate."""
        npv = self.calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
        assert npv == pytest.approx(49.21, rel=1e-2)

    # Edge case tests
    def test_npv_zero_rate(self):
        """Test NPV with zero discount rate returns sum of cashflows."""
        npv = self.calc.npv(rate=0.0, cashflows=[-1000, 300, 300, 300, 300])
        assert npv == pytest.approx(200.0, rel=1e-2)

    def test_npv_single_cashflow(self):
        """Test NPV with single cashflow."""
        npv = self.calc.npv(rate=0.08, cashflows=[-1000])
        assert npv == pytest.approx(-1000.0, rel=1e-2)

    def test_npv_all_positive(self):
        """Test NPV with all positive cashflows."""
        npv = self.calc.npv(rate=0.05, cashflows=[100, 200, 300])
        assert npv > 0

    def test_npv_all_negative(self):
        """Test NPV with all negative cashflows."""
        npv = self.calc.npv(rate=0.05, cashflows=[-100, -200, -300])
        assert npv < 0

    def test_npv_accepts_list(self):
        """Test NPV accepts list for cashflows."""
        npv = self.calc.npv(rate=0.08, cashflows=[-1000, 300, 300])
        assert isinstance(npv, float)

    def test_npv_accepts_tuple(self):
        """Test NPV accepts tuple for cashflows."""
        npv = self.calc.npv(rate=0.08, cashflows=(-1000, 300, 300))
        assert isinstance(npv, float)

    def test_npv_accepts_numpy_array(self):
        """Test NPV accepts numpy array for cashflows."""
        npv = self.calc.npv(rate=0.08, cashflows=np.array([-1000, 300, 300]))
        assert isinstance(npv, float)

    # Error case tests
    def test_npv_none_rate(self):
        """Test NPV with None rate raises ValueError."""
        with pytest.raises(ValueError, match="rate cannot be None"):
            self.calc.npv(rate=None, cashflows=[100, 200])

    def test_npv_none_cashflows(self):
        """Test NPV with None cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be None"):
            self.calc.npv(rate=0.08, cashflows=None)

    def test_npv_empty_cashflows(self):
        """Test NPV with empty cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be empty"):
            self.calc.npv(rate=0.08, cashflows=[])

    def test_npv_string_rate(self):
        """Test NPV with string rate raises TypeError."""
        with pytest.raises(TypeError, match="rate must be a numeric value"):
            self.calc.npv(rate="0.08", cashflows=[100, 200])

    def test_npv_non_numeric_cashflows(self):
        """Test NPV with non-numeric cashflows raises TypeError."""
        with pytest.raises(TypeError, match="cashflows must contain numeric values only"):
            self.calc.npv(rate=0.08, cashflows=[100, "abc", 300])


class TestIRR:
    """Tests for IRR (Internal Rate of Return) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_irr(self):
        """Test basic IRR calculation."""
        irr = self.calc.irr(cashflows=[-1000, 300, 300, 300, 300])
        assert irr == pytest.approx(0.0779, rel=1e-2)

    def test_irr_high_return(self):
        """Test IRR with high return scenario."""
        irr = self.calc.irr(cashflows=[-100, 60, 60, 60])
        assert irr == pytest.approx(0.3613, rel=1e-2)

    # Edge case tests
    def test_irr_accepts_list(self):
        """Test IRR accepts list for cashflows."""
        irr = self.calc.irr(cashflows=[-1000, 300, 300, 300])
        assert isinstance(irr, float)

    def test_irr_accepts_tuple(self):
        """Test IRR accepts tuple for cashflows."""
        irr = self.calc.irr(cashflows=(-1000, 300, 300, 300))
        assert isinstance(irr, float)

    def test_irr_accepts_numpy_array(self):
        """Test IRR accepts numpy array for cashflows."""
        irr = self.calc.irr(cashflows=np.array([-1000, 300, 300, 300]))
        assert isinstance(irr, float)

    # Error case tests
    def test_irr_none_cashflows(self):
        """Test IRR with None cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be None"):
            self.calc.irr(cashflows=None)

    def test_irr_empty_cashflows(self):
        """Test IRR with empty cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be empty"):
            self.calc.irr(cashflows=[])

    def test_irr_single_cashflow(self):
        """Test IRR with single cashflow raises ValueError."""
        with pytest.raises(ValueError, match="must contain at least 2 values"):
            self.calc.irr(cashflows=[-1000])

    def test_irr_all_positive(self):
        """Test IRR with all positive cashflows raises ValueError."""
        with pytest.raises(ValueError, match="must have at least one positive and one negative"):
            self.calc.irr(cashflows=[100, 200, 300])

    def test_irr_all_negative(self):
        """Test IRR with all negative cashflows raises ValueError."""
        with pytest.raises(ValueError, match="must have at least one positive and one negative"):
            self.calc.irr(cashflows=[-100, -200, -300])

    def test_irr_non_numeric_cashflows(self):
        """Test IRR with non-numeric cashflows raises TypeError."""
        with pytest.raises(TypeError, match="cashflows must contain numeric values only"):
            self.calc.irr(cashflows=[-1000, "abc", 300])


class TestMIRR:
    """Tests for MIRR (Modified Internal Rate of Return) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_mirr(self):
        """Test basic MIRR calculation."""
        mirr = self.calc.mirr(
            cashflows=[-1000, 300, 300, 300, 300],
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        assert mirr == pytest.approx(0.0943, rel=1e-2)

    def test_mirr_equal_rates(self):
        """Test MIRR with equal finance and reinvest rates."""
        mirr = self.calc.mirr(
            cashflows=[-1000, 300, 300, 300, 300],
            finance_rate=0.10,
            reinvest_rate=0.10
        )
        assert isinstance(mirr, float)

    # Edge case tests
    def test_mirr_accepts_list(self):
        """Test MIRR accepts list for cashflows."""
        mirr = self.calc.mirr(
            cashflows=[-1000, 300, 300],
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        assert isinstance(mirr, float)

    # Error case tests
    def test_mirr_none_cashflows(self):
        """Test MIRR with None cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be None"):
            self.calc.mirr(cashflows=None, finance_rate=0.10, reinvest_rate=0.12)

    def test_mirr_empty_cashflows(self):
        """Test MIRR with empty cashflows raises ValueError."""
        with pytest.raises(ValueError, match="cashflows cannot be empty"):
            self.calc.mirr(cashflows=[], finance_rate=0.10, reinvest_rate=0.12)

    def test_mirr_none_finance_rate(self):
        """Test MIRR with None finance_rate raises ValueError."""
        with pytest.raises(ValueError, match="finance_rate cannot be None"):
            self.calc.mirr(cashflows=[-1000, 300], finance_rate=None, reinvest_rate=0.12)

    def test_mirr_none_reinvest_rate(self):
        """Test MIRR with None reinvest_rate raises ValueError."""
        with pytest.raises(ValueError, match="reinvest_rate cannot be None"):
            self.calc.mirr(cashflows=[-1000, 300], finance_rate=0.10, reinvest_rate=None)

    def test_mirr_string_finance_rate(self):
        """Test MIRR with string finance_rate raises TypeError."""
        with pytest.raises(TypeError, match="finance_rate must be a numeric value"):
            self.calc.mirr(cashflows=[-1000, 300], finance_rate="0.10", reinvest_rate=0.12)

    def test_mirr_string_reinvest_rate(self):
        """Test MIRR with string reinvest_rate raises TypeError."""
        with pytest.raises(TypeError, match="reinvest_rate must be a numeric value"):
            self.calc.mirr(cashflows=[-1000, 300], finance_rate=0.10, reinvest_rate="0.12")

    def test_mirr_non_numeric_cashflows(self):
        """Test MIRR with non-numeric cashflows raises TypeError."""
        with pytest.raises(TypeError, match="cashflows must contain numeric values only"):
            self.calc.mirr(cashflows=[-1000, "abc"], finance_rate=0.10, reinvest_rate=0.12)


class TestPMT:
    """Tests for PMT (Payment) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_pmt(self):
        """Test basic PMT calculation for mortgage."""
        pmt = self.calc.pmt(rate=0.05/12, nper=360, pv=200000)
        assert pmt == pytest.approx(-1073.64, rel=1e-2)

    def test_pmt_with_fv(self):
        """Test PMT with future value."""
        pmt = self.calc.pmt(rate=0.05, nper=10, pv=1000, fv=500)
        assert isinstance(pmt, float)
        assert pmt < 0

    # Edge case tests
    def test_pmt_zero_rate(self):
        """Test PMT with zero interest rate."""
        pmt = self.calc.pmt(rate=0.0, nper=12, pv=1200)
        assert pmt == pytest.approx(-100.0, rel=1e-2)

    def test_pmt_single_period(self):
        """Test PMT with single period."""
        pmt = self.calc.pmt(rate=0.05, nper=1, pv=1000)
        assert pmt == pytest.approx(-1050.0, rel=1e-2)

    def test_pmt_when_begin(self):
        """Test PMT with payment at beginning of period."""
        pmt_end = self.calc.pmt(rate=0.05, nper=10, pv=1000, when='end')
        pmt_begin = self.calc.pmt(rate=0.05, nper=10, pv=1000, when='begin')
        assert pmt_end != pmt_begin

    def test_pmt_when_end(self):
        """Test PMT with explicit 'end' parameter."""
        pmt = self.calc.pmt(rate=0.05, nper=10, pv=1000, when='end')
        assert isinstance(pmt, float)

    # Error case tests
    def test_pmt_none_rate(self):
        """Test PMT with None rate raises ValueError."""
        with pytest.raises(ValueError, match="rate cannot be None"):
            self.calc.pmt(rate=None, nper=12, pv=1000)

    def test_pmt_none_nper(self):
        """Test PMT with None nper raises ValueError."""
        with pytest.raises(ValueError, match="nper cannot be None"):
            self.calc.pmt(rate=0.05, nper=None, pv=1000)

    def test_pmt_none_pv(self):
        """Test PMT with None pv raises ValueError."""
        with pytest.raises(ValueError, match="pv cannot be None"):
            self.calc.pmt(rate=0.05, nper=12, pv=None)

    def test_pmt_nper_less_than_one(self):
        """Test PMT with nper < 1 raises ValueError."""
        with pytest.raises(ValueError, match="nper must be at least 1"):
            self.calc.pmt(rate=0.05, nper=0, pv=1000)

    def test_pmt_invalid_when(self):
        """Test PMT with invalid when parameter raises ValueError."""
        with pytest.raises(ValueError, match="when must be 'end' or 'begin'"):
            self.calc.pmt(rate=0.05, nper=12, pv=1000, when='middle')

    def test_pmt_string_rate(self):
        """Test PMT with string rate raises TypeError."""
        with pytest.raises(TypeError, match="rate must be a numeric value"):
            self.calc.pmt(rate="0.05", nper=12, pv=1000)

    def test_pmt_string_fv(self):
        """Test PMT with string fv raises TypeError."""
        with pytest.raises(TypeError, match="fv must be a numeric value"):
            self.calc.pmt(rate=0.05, nper=12, pv=1000, fv="500")


class TestFV:
    """Tests for FV (Future Value) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_fv(self):
        """Test basic FV calculation."""
        fv = self.calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
        assert fv == pytest.approx(13816.45, rel=1e-2)

    def test_fv_with_pv(self):
        """Test FV with present value."""
        fv = self.calc.fv(rate=0.05, nper=10, pmt=-100, pv=1000)
        assert isinstance(fv, float)

    # Edge case tests
    def test_fv_when_begin(self):
        """Test FV with payment at beginning of period."""
        fv_end = self.calc.fv(rate=0.05, nper=10, pmt=-100, when='end')
        fv_begin = self.calc.fv(rate=0.05, nper=10, pmt=-100, when='begin')
        assert fv_end != fv_begin

    # Error case tests
    def test_fv_none_rate(self):
        """Test FV with None rate raises ValueError."""
        with pytest.raises(ValueError, match="rate cannot be None"):
            self.calc.fv(rate=None, nper=10, pmt=-100)

    def test_fv_none_nper(self):
        """Test FV with None nper raises ValueError."""
        with pytest.raises(ValueError, match="nper cannot be None"):
            self.calc.fv(rate=0.05, nper=None, pmt=-100)

    def test_fv_none_pmt(self):
        """Test FV with None pmt raises ValueError."""
        with pytest.raises(ValueError, match="pmt cannot be None"):
            self.calc.fv(rate=0.05, nper=10, pmt=None)

    def test_fv_nper_less_than_one(self):
        """Test FV with nper < 1 raises ValueError."""
        with pytest.raises(ValueError, match="nper must be at least 1"):
            self.calc.fv(rate=0.05, nper=0, pmt=-100)

    def test_fv_invalid_when(self):
        """Test FV with invalid when parameter raises ValueError."""
        with pytest.raises(ValueError, match="when must be 'end' or 'begin'"):
            self.calc.fv(rate=0.05, nper=10, pmt=-100, when='invalid')


class TestPV:
    """Tests for PV (Present Value) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_pv(self):
        """Test basic PV calculation."""
        pv = self.calc.pv(rate=0.05, nper=10, pmt=-100)
        assert pv == pytest.approx(772.17, rel=1e-2)

    def test_pv_with_fv(self):
        """Test PV with future value."""
        pv = self.calc.pv(rate=0.05, nper=10, pmt=-100, fv=1000)
        assert isinstance(pv, float)

    # Edge case tests
    def test_pv_when_begin(self):
        """Test PV with payment at beginning of period."""
        pv_end = self.calc.pv(rate=0.05, nper=10, pmt=-100, when='end')
        pv_begin = self.calc.pv(rate=0.05, nper=10, pmt=-100, when='begin')
        assert pv_end != pv_begin

    # Error case tests
    def test_pv_none_rate(self):
        """Test PV with None rate raises ValueError."""
        with pytest.raises(ValueError, match="rate cannot be None"):
            self.calc.pv(rate=None, nper=10, pmt=-100)

    def test_pv_none_nper(self):
        """Test PV with None nper raises ValueError."""
        with pytest.raises(ValueError, match="nper cannot be None"):
            self.calc.pv(rate=0.05, nper=None, pmt=-100)

    def test_pv_none_pmt(self):
        """Test PV with None pmt raises ValueError."""
        with pytest.raises(ValueError, match="pmt cannot be None"):
            self.calc.pv(rate=0.05, nper=10, pmt=None)

    def test_pv_nper_less_than_one(self):
        """Test PV with nper < 1 raises ValueError."""
        with pytest.raises(ValueError, match="nper must be at least 1"):
            self.calc.pv(rate=0.05, nper=0, pmt=-100)

    def test_pv_invalid_when(self):
        """Test PV with invalid when parameter raises ValueError."""
        with pytest.raises(ValueError, match="when must be 'end' or 'begin'"):
            self.calc.pv(rate=0.05, nper=10, pmt=-100, when='invalid')


class TestNPER:
    """Tests for NPER (Number of Periods) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_nper(self):
        """Test basic NPER calculation."""
        nper = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000)
        assert nper == pytest.approx(20.93, rel=1e-2)

    def test_nper_with_fv(self):
        """Test NPER with future value."""
        nper = self.calc.nper(rate=0.05, pmt=-100, pv=1000, fv=500)
        assert isinstance(nper, float)

    # Edge case tests
    def test_nper_when_begin(self):
        """Test NPER with payment at beginning of period."""
        nper_end = self.calc.nper(rate=0.05, pmt=-100, pv=1000, when='end')
        nper_begin = self.calc.nper(rate=0.05, pmt=-100, pv=1000, when='begin')
        assert nper_end != nper_begin

    # Error case tests
    def test_nper_none_rate(self):
        """Test NPER with None rate raises ValueError."""
        with pytest.raises(ValueError, match="rate cannot be None"):
            self.calc.nper(rate=None, pmt=-100, pv=1000)

    def test_nper_none_pmt(self):
        """Test NPER with None pmt raises ValueError."""
        with pytest.raises(ValueError, match="pmt cannot be None"):
            self.calc.nper(rate=0.05, pmt=None, pv=1000)

    def test_nper_none_pv(self):
        """Test NPER with None pv raises ValueError."""
        with pytest.raises(ValueError, match="pv cannot be None"):
            self.calc.nper(rate=0.05, pmt=-100, pv=None)

    def test_nper_invalid_when(self):
        """Test NPER with invalid when parameter raises ValueError."""
        with pytest.raises(ValueError, match="when must be 'end' or 'begin'"):
            self.calc.nper(rate=0.05, pmt=-100, pv=1000, when='invalid')


class TestRATE:
    """Tests for RATE (Interest Rate) calculation."""

    def setup_method(self):
        """Create calculator instance for each test."""
        self.calc = FinancialCalculator()

    # Happy path tests
    def test_basic_rate(self):
        """Test basic RATE calculation."""
        rate = self.calc.rate(nper=12, pmt=-100, pv=1200)
        assert rate == pytest.approx(0.0, abs=1e-2)

    def test_rate_with_fv(self):
        """Test RATE with future value."""
        rate = self.calc.rate(nper=10, pmt=-100, pv=1000, fv=500)
        assert isinstance(rate, float)

    # Edge case tests
    def test_rate_when_begin(self):
        """Test RATE with payment at beginning of period."""
        rate_end = self.calc.rate(nper=10, pmt=-100, pv=1000, when='end')
        rate_begin = self.calc.rate(nper=10, pmt=-100, pv=1000, when='begin')
        assert rate_end != rate_begin

    # Error case tests
    def test_rate_none_nper(self):
        """Test RATE with None nper raises ValueError."""
        with pytest.raises(ValueError, match="nper cannot be None"):
            self.calc.rate(nper=None, pmt=-100, pv=1000)

    def test_rate_none_pmt(self):
        """Test RATE with None pmt raises ValueError."""
        with pytest.raises(ValueError, match="pmt cannot be None"):
            self.calc.rate(nper=12, pmt=None, pv=1000)

    def test_rate_none_pv(self):
        """Test RATE with None pv raises ValueError."""
        with pytest.raises(ValueError, match="pv cannot be None"):
            self.calc.rate(nper=12, pmt=-100, pv=None)

    def test_rate_nper_less_than_one(self):
        """Test RATE with nper < 1 raises ValueError."""
        with pytest.raises(ValueError, match="nper must be at least 1"):
            self.calc.rate(nper=0, pmt=-100, pv=1000)

    def test_rate_invalid_when(self):
        """Test RATE with invalid when parameter raises ValueError."""
        with pytest.raises(ValueError, match="when must be 'end' or 'begin'"):
            self.calc.rate(nper=12, pmt=-100, pv=1000, when='invalid')
