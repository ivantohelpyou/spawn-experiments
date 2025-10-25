"""
FinancialCalculator - A user-friendly wrapper for numpy-financial library.

This module provides a simplified interface for common financial calculations
with comprehensive input validation and clear error messages.

Example:
    >>> calc = FinancialCalculator()
    >>> npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300])
    >>> print(f"NPV: ${npv:.2f}")
"""

import numpy as np
import numpy_financial as npf


class FinancialCalculator:
    """
    A user-friendly wrapper for numpy-financial library.

    Provides simplified access to common financial calculations with
    comprehensive input validation and clear error messages.

    All methods are instance methods but maintain no state. The class
    can be instantiated once and reused for multiple calculations.
    """

    def __init__(self):
        """
        Initialize the FinancialCalculator.

        No configuration required - all parameters passed to methods.
        """
        pass

    def npv(self, rate, cashflows):
        """
        Calculate Net Present Value of cash flow series.

        Args:
            rate (float): Discount rate per period (e.g., 0.08 for 8%)
            cashflows (array-like): Cash flows including initial investment.
                First element typically negative (initial investment).

        Returns:
            float: Net Present Value

        Raises:
            ValueError: If rate or cashflows is None, or cashflows is empty
            TypeError: If inputs contain non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> npv = calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
            >>> print(f"{npv:.2f}")  # 49.21 approximately
        """
        # Validate rate
        if rate is None:
            raise ValueError("rate cannot be None")
        if not isinstance(rate, (int, float, np.number)):
            raise TypeError("rate must be a numeric value")

        # Validate and convert cashflows
        if cashflows is None:
            raise ValueError("cashflows cannot be None")
        if len(cashflows) == 0:
            raise ValueError("cashflows cannot be empty")

        try:
            cashflows_array = np.asarray(cashflows, dtype=float)
        except (ValueError, TypeError):
            raise TypeError("cashflows must contain numeric values only")

        # Calculate NPV
        result = npf.npv(rate, cashflows_array)
        return float(result)

    def irr(self, cashflows):
        """
        Calculate Internal Rate of Return for cash flow series.

        Args:
            cashflows (array-like): Cash flows including initial investment.
                Must have at least one positive and one negative value.

        Returns:
            float: Internal Rate of Return (as decimal, e.g., 0.0779 for 7.79%)

        Raises:
            ValueError: If cashflows is None, empty, has < 2 values, has no
                sign change, or IRR calculation does not converge
            TypeError: If cashflows contains non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> irr = calc.irr(cashflows=[-100, 60, 60, 60])
            >>> print(f"{irr:.4f}")  # 0.3613 approximately
        """
        # Validate and convert cashflows
        if cashflows is None:
            raise ValueError("cashflows cannot be None")
        if len(cashflows) == 0:
            raise ValueError("cashflows cannot be empty")
        if len(cashflows) < 2:
            raise ValueError("cashflows must contain at least 2 values for IRR calculation")

        try:
            cashflows_array = np.asarray(cashflows, dtype=float)
        except (ValueError, TypeError):
            raise TypeError("cashflows must contain numeric values only")

        # Check for sign change
        if not (np.any(cashflows_array > 0) and np.any(cashflows_array < 0)):
            raise ValueError("cashflows must have at least one positive and one negative value")

        # Calculate IRR
        result = npf.irr(cashflows_array)

        # Check for convergence
        if np.isnan(result):
            raise ValueError("IRR calculation did not converge - no solution found")

        return float(result)

    def mirr(self, cashflows, finance_rate, reinvest_rate):
        """
        Calculate Modified Internal Rate of Return.

        Args:
            cashflows (array-like): Cash flows including initial investment
            finance_rate (float): Interest rate paid on negative cash flows
            reinvest_rate (float): Interest rate received on positive cash flows

        Returns:
            float: Modified Internal Rate of Return

        Raises:
            ValueError: If any required parameter is None or cashflows is empty
            TypeError: If inputs contain non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> mirr = calc.mirr(cashflows=[-1000, 300, 300, 300, 300],
            ...                  finance_rate=0.10, reinvest_rate=0.12)
            >>> print(f"{mirr:.4f}")  # 0.1032 approximately
        """
        # Validate cashflows
        if cashflows is None:
            raise ValueError("cashflows cannot be None")
        if len(cashflows) == 0:
            raise ValueError("cashflows cannot be empty")

        try:
            cashflows_array = np.asarray(cashflows, dtype=float)
        except (ValueError, TypeError):
            raise TypeError("cashflows must contain numeric values only")

        # Validate finance_rate
        if finance_rate is None:
            raise ValueError("finance_rate cannot be None")
        if not isinstance(finance_rate, (int, float, np.number)):
            raise TypeError("finance_rate must be a numeric value")

        # Validate reinvest_rate
        if reinvest_rate is None:
            raise ValueError("reinvest_rate cannot be None")
        if not isinstance(reinvest_rate, (int, float, np.number)):
            raise TypeError("reinvest_rate must be a numeric value")

        # Calculate MIRR
        result = npf.mirr(cashflows_array, finance_rate, reinvest_rate)
        return float(result)

    def pmt(self, rate, nper, pv, fv=0, when='end'):
        """
        Calculate periodic payment amount.

        Args:
            rate (float): Interest rate per period
            nper (int): Total number of payment periods
            pv (float): Present value (loan amount)
            fv (float, optional): Future value (default: 0)
            when (str, optional): When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Payment amount (negative value)

        Raises:
            ValueError: If required parameters are None, nper < 1, or when is invalid
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
            >>> print(f"{pmt:.2f}")  # -1073.64 approximately
        """
        # Validate rate
        if rate is None:
            raise ValueError("rate cannot be None")
        if not isinstance(rate, (int, float, np.number)):
            raise TypeError("rate must be a numeric value")

        # Validate nper
        if nper is None:
            raise ValueError("nper cannot be None")
        if not isinstance(nper, (int, float, np.number)):
            raise TypeError("nper must be a numeric value")
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate pv
        if pv is None:
            raise ValueError("pv cannot be None")
        if not isinstance(pv, (int, float, np.number)):
            raise TypeError("pv must be a numeric value")

        # Validate fv
        if not isinstance(fv, (int, float, np.number)):
            raise TypeError("fv must be a numeric value")

        # Validate and convert when
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        when_numeric = 0 if when == 'end' else 1

        # Calculate payment
        result = npf.pmt(rate, nper, pv, fv, when_numeric)
        return float(result)

    def fv(self, rate, nper, pmt, pv=0, when='end'):
        """
        Calculate future value.

        Args:
            rate (float): Interest rate per period
            nper (int): Total number of payment periods
            pmt (float): Payment amount per period
            pv (float, optional): Present value (default: 0)
            when (str, optional): When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Future value

        Raises:
            ValueError: If required parameters are None, nper < 1, or when is invalid
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
            >>> print(f"{fv:.2f}")  # 13816.45 approximately
        """
        # Validate rate
        if rate is None:
            raise ValueError("rate cannot be None")
        if not isinstance(rate, (int, float, np.number)):
            raise TypeError("rate must be a numeric value")

        # Validate nper
        if nper is None:
            raise ValueError("nper cannot be None")
        if not isinstance(nper, (int, float, np.number)):
            raise TypeError("nper must be a numeric value")
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate pmt
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if not isinstance(pmt, (int, float, np.number)):
            raise TypeError("pmt must be a numeric value")

        # Validate pv
        if not isinstance(pv, (int, float, np.number)):
            raise TypeError("pv must be a numeric value")

        # Validate and convert when
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        when_numeric = 0 if when == 'end' else 1

        # Calculate future value
        result = npf.fv(rate, nper, pmt, pv, when_numeric)
        return float(result)

    def pv(self, rate, nper, pmt, fv=0, when='end'):
        """
        Calculate present value.

        Args:
            rate (float): Interest rate per period
            nper (int): Total number of payment periods
            pmt (float): Payment amount per period
            fv (float, optional): Future value (default: 0)
            when (str, optional): When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Present value

        Raises:
            ValueError: If required parameters are None, nper < 1, or when is invalid
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> pv = calc.pv(rate=0.05, nper=10, pmt=-100)
            >>> print(f"{pv:.2f}")  # 772.17 approximately
        """
        # Validate rate
        if rate is None:
            raise ValueError("rate cannot be None")
        if not isinstance(rate, (int, float, np.number)):
            raise TypeError("rate must be a numeric value")

        # Validate nper
        if nper is None:
            raise ValueError("nper cannot be None")
        if not isinstance(nper, (int, float, np.number)):
            raise TypeError("nper must be a numeric value")
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate pmt
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if not isinstance(pmt, (int, float, np.number)):
            raise TypeError("pmt must be a numeric value")

        # Validate fv
        if not isinstance(fv, (int, float, np.number)):
            raise TypeError("fv must be a numeric value")

        # Validate and convert when
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        when_numeric = 0 if when == 'end' else 1

        # Calculate present value
        result = npf.pv(rate, nper, pmt, fv, when_numeric)
        return float(result)

    def nper(self, rate, pmt, pv, fv=0, when='end'):
        """
        Calculate number of periods.

        Args:
            rate (float): Interest rate per period
            pmt (float): Payment amount per period
            pv (float): Present value
            fv (float, optional): Future value (default: 0)
            when (str, optional): When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Number of periods (may be fractional)

        Raises:
            ValueError: If required parameters are None or when is invalid
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
            >>> print(f"{nper:.2f}")  # 21.54 approximately
        """
        # Validate rate
        if rate is None:
            raise ValueError("rate cannot be None")
        if not isinstance(rate, (int, float, np.number)):
            raise TypeError("rate must be a numeric value")

        # Validate pmt
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if not isinstance(pmt, (int, float, np.number)):
            raise TypeError("pmt must be a numeric value")

        # Validate pv
        if pv is None:
            raise ValueError("pv cannot be None")
        if not isinstance(pv, (int, float, np.number)):
            raise TypeError("pv must be a numeric value")

        # Validate fv
        if not isinstance(fv, (int, float, np.number)):
            raise TypeError("fv must be a numeric value")

        # Validate and convert when
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        when_numeric = 0 if when == 'end' else 1

        # Calculate number of periods
        result = npf.nper(rate, pmt, pv, fv, when_numeric)
        return float(result)

    def rate(self, nper, pmt, pv, fv=0, when='end'):
        """
        Calculate interest rate per period.

        Args:
            nper (int): Total number of payment periods
            pmt (float): Payment amount per period
            pv (float): Present value
            fv (float, optional): Future value (default: 0)
            when (str, optional): When payments are due ('end' or 'begin', default: 'end')

        Returns:
            float: Interest rate per period (as decimal)

        Raises:
            ValueError: If required parameters are None, nper < 1, or when is invalid
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> rate = calc.rate(nper=12, pmt=-100, pv=1200)
            >>> print(f"{rate:.4f}")  # ~0.0 approximately
        """
        # Validate nper
        if nper is None:
            raise ValueError("nper cannot be None")
        if not isinstance(nper, (int, float, np.number)):
            raise TypeError("nper must be a numeric value")
        if nper < 1:
            raise ValueError("nper must be at least 1")

        # Validate pmt
        if pmt is None:
            raise ValueError("pmt cannot be None")
        if not isinstance(pmt, (int, float, np.number)):
            raise TypeError("pmt must be a numeric value")

        # Validate pv
        if pv is None:
            raise ValueError("pv cannot be None")
        if not isinstance(pv, (int, float, np.number)):
            raise TypeError("pv must be a numeric value")

        # Validate fv
        if not isinstance(fv, (int, float, np.number)):
            raise TypeError("fv must be a numeric value")

        # Validate and convert when
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        when_numeric = 0 if when == 'end' else 1

        # Calculate rate
        result = npf.rate(nper, pmt, pv, fv, when_numeric)
        return float(result)
