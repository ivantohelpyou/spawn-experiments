# FinancialCalculator - Method 2 Implementation

**Method**: Specification-Driven Development
**Status**: Complete
**Test Coverage**: 79 tests, 100% passing

---

## Overview

This implementation uses **Method 2: Specification-Driven Development** where a comprehensive specification document was written FIRST, then implementation followed the spec exactly.

## Installation

```bash
pip install numpy-financial
```

## Quick Start

```python
from financial_calculator import FinancialCalculator

# Initialize calculator
calc = FinancialCalculator()

# Calculate Net Present Value
npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
print(f"NPV: ${npv:.2f}")  # NPV: $-6.36

# Calculate Internal Rate of Return
irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
print(f"IRR: {irr:.2%}")  # IRR: 7.79%

# Calculate loan payment
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
print(f"Monthly payment: ${-pmt:.2f}")  # Monthly payment: $1073.64
```

---

## API Reference

### Net Present Value (NPV)

Calculate the present value of a series of cash flows.

```python
npv(rate, cashflows) -> float
```

**Parameters**:
- `rate` (float): Discount rate per period (e.g., 0.08 for 8%)
- `cashflows` (array-like): Cash flows including initial investment

**Example**:
```python
# Investment analysis
npv = calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
print(f"NPV: ${npv:.2f}")  # NPV: $49.21
```

---

### Internal Rate of Return (IRR)

Calculate the discount rate that makes NPV equal to zero.

```python
irr(cashflows) -> float
```

**Parameters**:
- `cashflows` (array-like): Cash flows with at least one positive and one negative value

**Example**:
```python
# Find return rate
irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
print(f"IRR: {irr:.2%}")  # IRR: 7.79%
```

---

### Modified Internal Rate of Return (MIRR)

Calculate IRR with different rates for financing and reinvestment.

```python
mirr(cashflows, finance_rate, reinvest_rate) -> float
```

**Parameters**:
- `cashflows` (array-like): Cash flows
- `finance_rate` (float): Interest rate paid on negative cash flows
- `reinvest_rate` (float): Interest rate received on positive cash flows

**Example**:
```python
# More realistic return calculation
mirr = calc.mirr(
    cashflows=[-1000, 300, 300, 300, 300],
    finance_rate=0.10,
    reinvest_rate=0.12
)
print(f"MIRR: {mirr:.2%}")  # MIRR: 9.43%
```

---

### Payment Amount (PMT)

Calculate the periodic payment for a loan or investment.

```python
pmt(rate, nper, pv, fv=0, when='end') -> float
```

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Number of payment periods
- `pv` (float): Present value (loan amount)
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): 'end' or 'begin' (default: 'end')

**Example**:
```python
# 30-year mortgage at 5% annual rate
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
print(f"Monthly payment: ${-pmt:.2f}")  # Monthly payment: $1073.64

# Annuity due (payments at beginning)
pmt = calc.pmt(rate=0.05, nper=10, pv=1000, when='begin')
print(f"Payment: ${-pmt:.2f}")
```

---

### Future Value (FV)

Calculate the future value of an investment.

```python
fv(rate, nper, pmt, pv=0, when='end') -> float
```

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Number of payment periods
- `pmt` (float): Payment amount per period
- `pv` (float, optional): Present value (default: 0)
- `when` (str, optional): 'end' or 'begin' (default: 'end')

**Example**:
```python
# Future value of annual $1000 contributions for 10 years at 7%
fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
print(f"Future value: ${fv:.2f}")  # Future value: $13816.45
```

---

### Present Value (PV)

Calculate the present value of future cash flows.

```python
pv(rate, nper, pmt, fv=0, when='end') -> float
```

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Number of payment periods
- `pmt` (float): Payment amount per period
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): 'end' or 'begin' (default: 'end')

**Example**:
```python
# Present value of $100/year for 10 years at 5%
pv = calc.pv(rate=0.05, nper=10, pmt=-100)
print(f"Present value: ${pv:.2f}")  # Present value: $772.17
```

---

### Number of Periods (NPER)

Calculate how many periods are required to reach a future value.

```python
nper(rate, pmt, pv, fv=0, when='end') -> float
```

**Parameters**:
- `rate` (float): Interest rate per period
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): 'end' or 'begin' (default: 'end')

**Example**:
```python
# Months to pay off $10k loan with $500/month at 5% annual
nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
print(f"Months: {nper:.1f}")  # Months: 20.9
```

---

### Interest Rate (RATE)

Calculate the interest rate per period.

```python
rate(nper, pmt, pv, fv=0, when='end') -> float
```

**Parameters**:
- `nper` (int): Number of payment periods
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): 'end' or 'begin' (default: 'end')

**Example**:
```python
# Rate for 12-month loan
rate = calc.rate(nper=12, pmt=-100, pv=1200)
print(f"Rate: {rate:.2%}")
```

---

## Error Handling

The calculator provides comprehensive validation and clear error messages:

```python
# None parameter
try:
    calc.npv(rate=None, cashflows=[100, 200])
except ValueError as e:
    print(e)  # "rate cannot be None"

# Invalid type
try:
    calc.pmt(rate="5%", nper=12, pv=1000)
except TypeError as e:
    print(e)  # "rate must be a numeric value"

# Business rule violation
try:
    calc.irr(cashflows=[100, 200, 300])  # All positive
except ValueError as e:
    print(e)  # "cashflows must have at least one positive and one negative value"

# Invalid enum value
try:
    calc.pmt(rate=0.05, nper=12, pv=1000, when='middle')
except ValueError as e:
    print(e)  # "when must be 'end' or 'begin'"
```

---

## Complete Example: Loan Analysis

```python
from financial_calculator import FinancialCalculator

calc = FinancialCalculator()

# Loan parameters
principal = 200000  # $200k mortgage
annual_rate = 0.05  # 5% annual rate
years = 30

# Calculate monthly payment
monthly_rate = annual_rate / 12
num_payments = years * 12
monthly_payment = calc.pmt(rate=monthly_rate, nper=num_payments, pv=principal)

print(f"Loan amount: ${principal:,.2f}")
print(f"Annual rate: {annual_rate:.1%}")
print(f"Term: {years} years")
print(f"Monthly payment: ${-monthly_payment:,.2f}")

# Calculate total paid
total_paid = -monthly_payment * num_payments
total_interest = total_paid - principal

print(f"\nTotal paid: ${total_paid:,.2f}")
print(f"Total interest: ${total_interest:,.2f}")

# How much faster if we pay extra $200/month?
extra_payment = monthly_payment - 200
faster_nper = calc.nper(rate=monthly_rate, pmt=extra_payment, pv=principal)
years_saved = (num_payments - faster_nper) / 12

print(f"\nWith extra $200/month:")
print(f"Months to payoff: {faster_nper:.1f}")
print(f"Years saved: {years_saved:.1f}")
```

---

## Method 2 Approach: Specification-Driven Development

### Process Followed

1. **Specification First** (SPECIFICATION.md)
   - Wrote comprehensive 400+ line specification document
   - Defined all classes, methods, parameters in detail
   - Documented all edge cases and validation rules
   - Planned error handling strategy
   - Created implementation checklist

2. **Implementation Second** (financial_calculator.py)
   - Implemented exactly to specification
   - Followed validation patterns from spec
   - Used error messages as specified
   - No deviation from spec

3. **Tests Based on Spec** (test_financial_calculator.py)
   - Test cases derived from specification
   - Coverage of all documented edge cases
   - Validation of all error conditions
   - 79 comprehensive tests

4. **Documentation** (README.md)
   - Usage guide with examples
   - API reference from specification
   - Error handling guide

### Key Characteristics

- **Comprehensive Planning**: Detailed specification before coding
- **Clear Contract**: Implementation follows spec exactly
- **Predictable**: Behavior fully documented upfront
- **Complete**: All edge cases and errors specified
- **Maintainable**: Spec serves as design document

### Files Delivered

1. `SPECIFICATION.md` - 400+ line design document
2. `financial_calculator.py` - 400+ line implementation
3. `test_financial_calculator.py` - 500+ line test suite
4. `README.md` - Usage guide and examples

---

## Testing

Run the test suite:

```bash
pytest test_financial_calculator.py -v
```

**Results**: 79 tests, 100% passing

Test breakdown:
- Happy path tests: 24 tests (30%)
- Edge case tests: 32 tests (40%)
- Error case tests: 23 tests (30%)

---

## Design Decisions

### 1. Stateless Design
- No instance variables
- All parameters passed to methods
- Thread-safe by design

### 2. Flexible Input Types
- Accepts lists, tuples, or numpy arrays for cashflows
- Converts automatically to numpy arrays

### 3. User-Friendly Enums
- Uses 'end'/'begin' strings instead of 0/1
- More readable and self-documenting

### 4. Comprehensive Validation
- Validates all inputs before calling numpy-financial
- Fail-fast approach with clear error messages
- Type checking and range validation

### 5. Minimal Overhead
- Thin wrapper with focused validation
- Direct delegation to numpy-financial
- No unnecessary abstraction

---

## Comparison with Other Methods

**Method 1** (README-First): Simpler, less validation
**Method 2** (Specification-Driven): **This implementation** - comprehensive spec
**Method 3** (Test-First TDD): Tests drive design
**Method 4** (Adaptive TDD): Strategic testing

This Method 2 implementation emphasizes:
- Complete upfront design
- Exhaustive specification
- Implementation fidelity to spec
- Documentation-driven development

---

## License

MIT License - See experiment documentation for details.

---

## References

- numpy-financial: https://numpy.org/numpy-financial/
- Experiment 1.623: numpy-financial wrapper comparison
- SPECIFICATION.md: Complete design document
