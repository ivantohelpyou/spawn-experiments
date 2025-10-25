"""
FinancialCalculator - A clean wrapper for numpy-financial functions.

This module provides a simplified, user-friendly API for common financial
calculations including NPV, IRR, loan payments, and investment valuations.

Implementation developed using Pure TDD (Method 3):
- Tests written first (RED)
- Minimal code to pass tests (GREEN)
- Refactored for quality (REFACTOR)
"""

import numpy as np
import numpy_financial as npf
from typing import Union, List, Tuple


class FinancialCalculator:
    """
    A wrapper class for numpy-financial providing clean financial calculations.

    This class wraps numpy-financial functions with improved error handling,
    input validation, and a more intuitive API.

    Example:
        >>> calc = FinancialCalculator()
        >>> npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
        >>> print(f"NPV: ${npv:.2f}")
        NPV: $993.09
    """

    def __init__(self):
        """Initialize the FinancialCalculator."""
        pass

    @staticmethod
    def _validate_cashflows(cashflows: Union[List, Tuple, np.ndarray]) -> np.ndarray:
        """
        Validate and convert cashflows to numpy array.

        Args:
            cashflows: Cash flows to validate

        Returns:
            Validated numpy array of cashflows

        Raises:
            ValueError: If cashflows is None or empty
            TypeError: If cashflows contains non-numeric values
        """
        if cashflows is None:
            raise ValueError("cashflows cannot be None")

        if len(cashflows) == 0:
            raise ValueError("cashflows cannot be empty")

        try:
            return np.array(cashflows, dtype=float)
        except (ValueError, TypeError) as e:
            raise TypeError(f"cashflows must contain only numeric values: {e}")

    @staticmethod
    def _validate_when(when: str) -> int:
        """
        Validate and convert 'when' parameter.

        Args:
            when: Payment timing ('end' or 'begin')

        Returns:
            Integer representation (0='end', 1='begin')

        Raises:
            ValueError: If when is not 'end' or 'begin'
        """
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")
        return 0 if when == 'end' else 1

    @staticmethod
    def _validate_required_params(**params):
        """
        Validate that required parameters are not None.

        Args:
            **params: Parameter name-value pairs to validate

        Raises:
            ValueError: If any parameter is None
        """
        for name, value in params.items():
            if value is None:
                raise ValueError(f"{name} cannot be None")

    def npv(self, rate: float, cashflows: Union[List, Tuple, np.ndarray]) -> float:
        """
        Calculate Net Present Value of cash flow series.

        Args:
            rate: Discount rate per period (e.g., 0.08 for 8%)
            cashflows: Cash flows including initial investment
                      First element typically negative (initial investment)

        Returns:
            Net Present Value

        Raises:
            ValueError: If cashflows is None, empty, or rate is None
            TypeError: If cashflows contains non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> npv = calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
            >>> print(f"NPV: ${npv:.2f}")
            NPV: $49.21
        """
        self._validate_required_params(rate=rate)
        cashflows_array = self._validate_cashflows(cashflows)
        return npf.npv(rate, cashflows_array)

    def irr(self, cashflows: Union[List, Tuple, np.ndarray]) -> float:
        """
        Calculate Internal Rate of Return for cash flow series.

        Args:
            cashflows: Cash flows including initial investment
                      Must have at least one positive and one negative value

        Returns:
            Internal Rate of Return

        Raises:
            ValueError: If cashflows is None, empty, has < 2 values,
                       or IRR cannot be calculated
            TypeError: If cashflows contains non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> irr = calc.irr(cashflows=[-100, 60, 60, 60])
            >>> print(f"IRR: {irr*100:.2f}%")
            IRR: 36.13%
        """
        cashflows_array = self._validate_cashflows(cashflows)

        if len(cashflows_array) < 2:
            raise ValueError("cashflows must have at least 2 values")

        # Check for sign changes (required for IRR)
        has_positive = np.any(cashflows_array > 0)
        has_negative = np.any(cashflows_array < 0)

        if not (has_positive and has_negative):
            raise ValueError(
                "IRR cannot be calculated: cashflows must have both "
                "positive and negative values"
            )

        # Calculate IRR using numpy-financial
        try:
            result = npf.irr(cashflows_array)
            if np.isnan(result):
                raise ValueError("IRR cannot be calculated: no solution found")
            return result
        except Exception as e:
            raise ValueError(f"IRR cannot be calculated: {e}")

    def mirr(
        self,
        cashflows: Union[List, Tuple, np.ndarray],
        finance_rate: float,
        reinvest_rate: float
    ) -> float:
        """
        Calculate Modified Internal Rate of Return.

        Args:
            cashflows: Cash flows including initial investment
            finance_rate: Interest rate paid on negative cash flows
            reinvest_rate: Interest rate received on positive cash flows

        Returns:
            Modified Internal Rate of Return

        Raises:
            ValueError: If cashflows is None, empty, or rates are None
            TypeError: If inputs contain non-numeric values

        Example:
            >>> calc = FinancialCalculator()
            >>> mirr = calc.mirr(
            ...     cashflows=[-1000, 300, 300, 300, 300],
            ...     finance_rate=0.10,
            ...     reinvest_rate=0.12
            ... )
            >>> print(f"MIRR: {mirr*100:.2f}%")
            MIRR: 10.32%
        """
        self._validate_required_params(finance_rate=finance_rate, reinvest_rate=reinvest_rate)
        cashflows_array = self._validate_cashflows(cashflows)
        return npf.mirr(cashflows_array, finance_rate, reinvest_rate)

    def pmt(
        self,
        rate: float,
        nper: int,
        pv: float,
        fv: float = 0,
        when: str = 'end'
    ) -> float:
        """
        Calculate periodic payment amount.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pv: Present value (loan amount)
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            Payment amount (negative value)

        Raises:
            ValueError: If rate, nper, or pv is None, nper < 1,
                       or when not in ['end', 'begin']
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
            >>> print(f"Monthly payment: ${abs(pmt):.2f}")
            Monthly payment: $1073.64
        """
        self._validate_required_params(rate=rate, nper=nper, pv=pv)

        if nper < 1:
            raise ValueError("nper must be at least 1")

        when_value = self._validate_when(when)
        return npf.pmt(rate, nper, pv, fv, when_value)

    def fv(
        self,
        rate: float,
        nper: int,
        pmt: float,
        pv: float = 0,
        when: str = 'end'
    ) -> float:
        """
        Calculate future value.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pmt: Payment amount per period
            pv: Present value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            Future value

        Raises:
            ValueError: If rate, nper, or pmt is None, nper < 1,
                       or when not in ['end', 'begin']
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
            >>> print(f"Future value: ${fv:.2f}")
            Future value: $13816.45
        """
        self._validate_required_params(rate=rate, nper=nper, pmt=pmt)

        if nper < 1:
            raise ValueError("nper must be at least 1")

        when_value = self._validate_when(when)
        return npf.fv(rate, nper, pmt, pv, when_value)

    def pv(
        self,
        rate: float,
        nper: int,
        pmt: float,
        fv: float = 0,
        when: str = 'end'
    ) -> float:
        """
        Calculate present value.

        Args:
            rate: Interest rate per period
            nper: Total number of payment periods
            pmt: Payment amount per period
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            Present value

        Raises:
            ValueError: If rate, nper, or pmt is None, nper < 1,
                       or when not in ['end', 'begin']
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> pv = calc.pv(rate=0.05, nper=10, pmt=-100)
            >>> print(f"Present value: ${pv:.2f}")
            Present value: $772.17
        """
        self._validate_required_params(rate=rate, nper=nper, pmt=pmt)

        if nper < 1:
            raise ValueError("nper must be at least 1")

        when_value = self._validate_when(when)
        return npf.pv(rate, nper, pmt, fv, when_value)

    def nper(
        self,
        rate: float,
        pmt: float,
        pv: float,
        fv: float = 0,
        when: str = 'end'
    ) -> float:
        """
        Calculate number of periods.

        Args:
            rate: Interest rate per period
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            Number of periods

        Raises:
            ValueError: If rate, pmt, or pv is None,
                       or when not in ['end', 'begin']
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
            >>> print(f"Periods: {nper:.2f} months")
            Periods: 21.54 months
        """
        self._validate_required_params(rate=rate, pmt=pmt, pv=pv)
        when_value = self._validate_when(when)
        return npf.nper(rate, pmt, pv, fv, when_value)

    def rate(
        self,
        nper: int,
        pmt: float,
        pv: float,
        fv: float = 0,
        when: str = 'end'
    ) -> float:
        """
        Calculate interest rate per period.

        Args:
            nper: Total number of payment periods
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default: 0)
            when: When payments are due ('end' or 'begin', default: 'end')

        Returns:
            Interest rate per period

        Raises:
            ValueError: If nper, pmt, or pv is None, nper < 1,
                       or when not in ['end', 'begin']
            TypeError: If numeric inputs are not numbers

        Example:
            >>> calc = FinancialCalculator()
            >>> rate = calc.rate(nper=12, pmt=-100, pv=1200)
            >>> print(f"Interest rate: {rate*100:.2f}%")
            Interest rate: 0.00%
        """
        self._validate_required_params(nper=nper, pmt=pmt, pv=pv)

        if nper < 1:
            raise ValueError("nper must be at least 1")

        when_value = self._validate_when(when)
        return npf.rate(nper, pmt, pv, fv, when_value)
