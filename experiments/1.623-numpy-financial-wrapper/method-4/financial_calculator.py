"""
FinancialCalculator: A user-friendly wrapper for numpy-financial.

Provides simplified API for common financial calculations with robust
input validation and clear error messages.

Implementation using Adaptive TDD (Method 4):
- Focus on high-risk areas (IRR convergence, input validation, edge cases)
- Strategic error handling where it matters most
- Trust numpy-financial for low-risk calculations
"""

import numpy as np
import numpy_financial as npf


class FinancialCalculator:
    """
    Wrapper for numpy-financial providing clean API for financial calculations.

    All monetary values follow Excel convention:
    - Negative: Cash outflows (payments, investments)
    - Positive: Cash inflows (receipts, returns)

    Example:
        calc = FinancialCalculator()
        npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
        irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
        pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
    """

    def __init__(self):
        """Initialize the financial calculator."""
        pass

    def npv(self, rate, cashflows):
        """
        Calculate Net Present Value of cash flow series.

        Args:
            rate: Discount rate per period (e.g., 0.08 for 8%)
            cashflows: Cash flows including initial investment (list, tuple, or array)

        Returns:
            float: Net Present Value

        Raises:
            ValueError: If rate is None or cashflows is None/empty
            TypeError: If cashflows contains non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
            49.21
        """
        # HIGH RISK: Validate inputs
        if rate is None:
            raise ValueError("rate cannot be None")
        if cashflows is None:
            raise ValueError("cashflows cannot be None")

        # Convert to array for validation
        try:
            cf_array = np.array(cashflows, dtype=float)
        except (ValueError, TypeError) as e:
            raise TypeError(f"cashflows must contain numeric values: {e}")

        if len(cf_array) == 0:
            raise ValueError("cashflows cannot be empty")

        # Call numpy-financial
        return float(npf.npv(rate, cf_array))

    def irr(self, cashflows):
        """
        Calculate Internal Rate of Return for cash flow series.

        Args:
            cashflows: Cash flows including initial investment (list, tuple, or array)
                      Must have at least one positive and one negative value

        Returns:
            float: Internal Rate of Return

        Raises:
            ValueError: If cashflows is None, empty, has < 2 values, or IRR cannot be calculated
            TypeError: If cashflows contains non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.irr(cashflows=[-100, 60, 60, 60])
            0.3613
        """
        # HIGH RISK: Validate inputs
        if cashflows is None:
            raise ValueError("cashflows cannot be None")

        # Convert to array for validation
        try:
            cf_array = np.array(cashflows, dtype=float)
        except (ValueError, TypeError) as e:
            raise TypeError(f"cashflows must contain numeric values: {e}")

        if len(cf_array) == 0:
            raise ValueError("cashflows cannot be empty")
        if len(cf_array) < 2:
            raise ValueError("cashflows must have at least 2 values")

        # HIGH RISK: Check for sign changes (required for IRR)
        has_positive = np.any(cf_array > 0)
        has_negative = np.any(cf_array < 0)
        if not (has_positive and has_negative):
            raise ValueError(
                "IRR cannot be calculated: cashflows must have both positive and negative values"
            )

        # HIGH RISK: Call numpy-financial and handle convergence failures
        try:
            result = npf.irr(cf_array)
            # Check if result is NaN (convergence failure)
            if np.isnan(result):
                raise ValueError("IRR cannot be calculated: no solution found (convergence failure)")
            return float(result)
        except Exception as e:
            # Catch any numpy-financial errors and provide clear message
            if "IRR" not in str(e):
                raise ValueError(f"IRR cannot be calculated: {e}")
            raise

    def mirr(self, cashflows, finance_rate, reinvest_rate):
        """
        Calculate Modified Internal Rate of Return.

        Args:
            cashflows: Cash flows including initial investment (list, tuple, or array)
            finance_rate: Interest rate paid on negative cash flows
            reinvest_rate: Interest rate received on positive cash flows

        Returns:
            float: Modified Internal Rate of Return

        Raises:
            ValueError: If cashflows is None/empty or rates are None
            TypeError: If inputs contain non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.mirr(cashflows=[-1000, 300, 300, 300, 300],
            ...           finance_rate=0.10, reinvest_rate=0.12)
            0.1032
        """
        # HIGH RISK: Validate inputs
        if cashflows is None:
            raise ValueError("cashflows cannot be None")
        if finance_rate is None:
            raise ValueError("finance_rate cannot be None")
        if reinvest_rate is None:
            raise ValueError("reinvest_rate cannot be None")

        # Convert to array for validation
        try:
            cf_array = np.array(cashflows, dtype=float)
        except (ValueError, TypeError) as e:
            raise TypeError(f"cashflows must contain numeric values: {e}")

        if len(cf_array) == 0:
            raise ValueError("cashflows cannot be empty")

        # Call numpy-financial
        return float(npf.mirr(cf_array, finance_rate, reinvest_rate))

    def pmt(self, rate, nper, pv, fv=0, when='end'):
        """
        Calculate periodic payment amount.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pv: Present value (loan amount)
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Payment amount (negative value indicates cash outflow)

        Raises:
            ValueError: If rate/nper/pv is None, nper < 1, or invalid when value
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.pmt(rate=0.05/12, nper=360, pv=200000)
            -1073.64
        """
        # HIGH RISK: Validate required inputs
        if rate is None:
            raise ValueError("rate cannot be None")
        if nper is None:
            raise ValueError("nper cannot be None")
        if pv is None:
            raise ValueError("pv cannot be None")

        # Validate nper range
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate when parameter
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        # Convert when to numpy-financial convention (0='end', 1='begin')
        when_numeric = 0 if when == 'end' else 1

        # Call numpy-financial
        return float(npf.pmt(rate, nper, pv, fv, when_numeric))

    def fv(self, rate, nper, pmt, pv=0, when='end'):
        """
        Calculate future value.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pmt: Payment amount per period
            pv: Present value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Future value

        Raises:
            ValueError: If rate/nper/pmt is None, nper < 1, or invalid when value
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
            13816.45
        """
        # HIGH RISK: Validate required inputs
        if rate is None:
            raise ValueError("rate cannot be None")
        if nper is None:
            raise ValueError("nper cannot be None")
        if pmt is None:
            raise ValueError("pmt cannot be None")

        # Validate nper range
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate when parameter
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        # Convert when to numpy-financial convention
        when_numeric = 0 if when == 'end' else 1

        # Call numpy-financial
        return float(npf.fv(rate, nper, pmt, pv, when_numeric))

    def pv(self, rate, nper, pmt, fv=0, when='end'):
        """
        Calculate present value.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pmt: Payment amount per period
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Present value

        Raises:
            ValueError: If rate/nper/pmt is None, nper < 1, or invalid when value
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.pv(rate=0.05, nper=10, pmt=-100)
            772.17
        """
        # HIGH RISK: Validate required inputs
        if rate is None:
            raise ValueError("rate cannot be None")
        if nper is None:
            raise ValueError("nper cannot be None")
        if pmt is None:
            raise ValueError("pmt cannot be None")

        # Validate nper range
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate when parameter
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        # Convert when to numpy-financial convention
        when_numeric = 0 if when == 'end' else 1

        # Call numpy-financial
        return float(npf.pv(rate, nper, pmt, fv, when_numeric))

    def nper(self, rate, pmt, pv, fv=0, when='end'):
        """
        Calculate number of periods.

        Args:
            rate: Interest rate per period
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Number of periods

        Raises:
            ValueError: If rate/pmt/pv is None or invalid when value
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.nper(rate=0.05/12, pmt=-500, pv=10000)
            21.54
        """
        # HIGH RISK: Validate required inputs
        if rate is None:
            raise ValueError("rate cannot be None")
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if pv is None:
            raise ValueError("pv cannot be None")

        # Validate when parameter
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        # Convert when to numpy-financial convention
        when_numeric = 0 if when == 'end' else 1

        # Call numpy-financial
        return float(npf.nper(rate, pmt, pv, fv, when_numeric))

    def rate(self, nper, pmt, pv, fv=0, when='end'):
        """
        Calculate interest rate per period.

        Args:
            nper: Total number of payment periods
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Interest rate per period

        Raises:
            ValueError: If nper/pmt/pv is None, nper < 1, or invalid when value
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> calc.rate(nper=12, pmt=-100, pv=1200)
            0.0
        """
        # HIGH RISK: Validate required inputs
        if nper is None:
            raise ValueError("nper cannot be None")
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if pv is None:
            raise ValueError("pv cannot be None")

        # Validate nper range
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate when parameter
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        # Convert when to numpy-financial convention
        when_numeric = 0 if when == 'end' else 1

        # Call numpy-financial
        return float(npf.rate(nper, pmt, pv, fv, when_numeric))
