"""
Tests for Financial Calculator - Method 1
"""

import pytest
from financial_calculator import FinancialCalculator


class TestFinancialCalculator:
    """Test suite for FinancialCalculator"""

    def setup_method(self):
        """Setup test fixture"""
        self.calc = FinancialCalculator()

    def test_npv_basic(self):
        """Test basic NPV calculation"""
        result = self.calc.npv(0.08, [-1000, 300, 300, 300, 300])
        assert abs(result - (-6.36)) < 1.0  # Approximate match

    def test_npv_empty_cashflows(self):
        """Test NPV with empty cashflows"""
        with pytest.raises(ValueError, match="empty"):
            self.calc.npv(0.08, [])

    def test_irr_basic(self):
        """Test basic IRR calculation"""
        result = self.calc.irr([-1000, 300, 300, 300, 300])
        assert abs(result - 0.0779) < 0.001  # Approximate match

    def test_irr_empty_cashflows(self):
        """Test IRR with empty cashflows"""
        with pytest.raises(ValueError):
            self.calc.irr([])

    def test_irr_single_cashflow(self):
        """Test IRR with single cashflow"""
        with pytest.raises(ValueError, match="at least 2"):
            self.calc.irr([-1000])

    def test_pmt_mortgage(self):
        """Test PMT for mortgage calculation"""
        result = self.calc.pmt(rate=0.05/12, nper=360, pv=200000)
        assert abs(result - (-1073.64)) < 1.0

    def test_pmt_invalid_nper(self):
        """Test PMT with invalid nper"""
        with pytest.raises(ValueError, match="must be >= 1"):
            self.calc.pmt(rate=0.05/12, nper=0, pv=200000)

    def test_pmt_invalid_when(self):
        """Test PMT with invalid when parameter"""
        with pytest.raises(ValueError, match="must be 'end' or 'begin'"):
            self.calc.pmt(rate=0.05/12, nper=360, pv=200000, when='middle')

    def test_fv_basic(self):
        """Test basic FV calculation"""
        result = self.calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
        assert abs(result - 13816.45) < 1.0

    def test_pv_basic(self):
        """Test basic PV calculation"""
        result = self.calc.pv(rate=0.05, nper=10, pmt=-100)
        assert abs(result - 772.17) < 1.0

    def test_nper_basic(self):
        """Test basic NPER calculation"""
        result = self.calc.nper(rate=0.05/12, pmt=-500, pv=10000)
        assert result > 20 and result < 23  # Approximate range

    def test_rate_basic(self):
        """Test basic RATE calculation"""
        result = self.calc.rate(nper=12, pmt=-100, pv=1200)
        assert abs(result) < 0.01  # Close to zero for break-even

    def test_mirr_basic(self):
        """Test basic MIRR calculation"""
        result = self.calc.mirr(
            cashflows=[-1000, 300, 300, 300, 300],
            finance_rate=0.10,
            reinvest_rate=0.12
        )
        assert abs(result - 0.1032) < 0.01
