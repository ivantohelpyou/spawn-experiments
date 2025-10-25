"""
Financial Calculator - Method 1 (Immediate Implementation)
Wrapper for numpy-financial functions
"""

import numpy as np
import numpy_financial as npf


class FinancialCalculator:
    """
    Simple wrapper for numpy-financial functions.
    Provides clean API for common financial calculations.
    """

    def npv(self, rate, cashflows):
        """
        Calculate Net Present Value.

        Args:
            rate: Discount rate per period
            cashflows: Array of cash flows

        Returns:
            Net present value
        """
        if not cashflows:
            raise ValueError("Cashflows cannot be empty")

        return npf.npv(rate, cashflows)

    def irr(self, cashflows):
        """
        Calculate Internal Rate of Return.

        Args:
            cashflows: Array of cash flows

        Returns:
            Internal rate of return
        """
        if not cashflows:
            raise ValueError("Cashflows cannot be empty")
        if len(cashflows) < 2:
            raise ValueError("IRR requires at least 2 cashflows")

        result = npf.irr(cashflows)

        # Check if IRR calculation failed
        if np.isnan(result):
            raise ValueError("IRR calculation failed - no solution found")

        return result

    def mirr(self, cashflows, finance_rate, reinvest_rate):
        """
        Calculate Modified Internal Rate of Return.

        Args:
            cashflows: Array of cash flows
            finance_rate: Interest rate on negative cash flows
            reinvest_rate: Interest rate on positive cash flows

        Returns:
            Modified internal rate of return
        """
        if not cashflows:
            raise ValueError("Cashflows cannot be empty")

        return npf.mirr(cashflows, finance_rate, reinvest_rate)

    def pmt(self, rate, nper, pv, fv=0, when='end'):
        """
        Calculate payment amount.

        Args:
            rate: Interest rate per period
            nper: Number of periods
            pv: Present value (loan amount)
            fv: Future value (default 0)
            when: When payments are due ('end' or 'begin')

        Returns:
            Payment amount (negative value)
        """
        if nper < 1:
            raise ValueError("nper must be >= 1")
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        when_val = 0 if when == 'end' else 1
        return npf.pmt(rate, nper, pv, fv, when_val)

    def fv(self, rate, nper, pmt, pv=0, when='end'):
        """
        Calculate future value.

        Args:
            rate: Interest rate per period
            nper: Number of periods
            pmt: Payment amount per period
            pv: Present value (default 0)
            when: When payments are due ('end' or 'begin')

        Returns:
            Future value
        """
        if nper < 1:
            raise ValueError("nper must be >= 1")
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        when_val = 0 if when == 'end' else 1
        return npf.fv(rate, nper, pmt, pv, when_val)

    def pv(self, rate, nper, pmt, fv=0, when='end'):
        """
        Calculate present value.

        Args:
            rate: Interest rate per period
            nper: Number of periods
            pmt: Payment amount per period
            fv: Future value (default 0)
            when: When payments are due ('end' or 'begin')

        Returns:
            Present value
        """
        if nper < 1:
            raise ValueError("nper must be >= 1")
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        when_val = 0 if when == 'end' else 1
        return npf.pv(rate, nper, pmt, fv, when_val)

    def nper(self, rate, pmt, pv, fv=0, when='end'):
        """
        Calculate number of periods.

        Args:
            rate: Interest rate per period
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default 0)
            when: When payments are due ('end' or 'begin')

        Returns:
            Number of periods
        """
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        when_val = 0 if when == 'end' else 1
        return npf.nper(rate, pmt, pv, fv, when_val)

    def rate(self, nper, pmt, pv, fv=0, when='end'):
        """
        Calculate interest rate per period.

        Args:
            nper: Number of periods
            pmt: Payment amount per period
            pv: Present value
            fv: Future value (default 0)
            when: When payments are due ('end' or 'begin')

        Returns:
            Interest rate per period
        """
        if nper < 1:
            raise ValueError("nper must be >= 1")
        if when not in ['end', 'begin']:
            raise ValueError("when must be 'end' or 'begin'")

        when_val = 0 if when == 'end' else 1
        return npf.rate(nper, pmt, pv, fv, when_val)
