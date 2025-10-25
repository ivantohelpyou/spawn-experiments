# Task Specification: numpy-financial Wrapper

**Experiment**: 1.623
**Target Library**: numpy-financial (Excel financial functions for Python)
**Task**: Create a clean, user-friendly wrapper for numpy-financial

---

## Requirements

### Core Functionality

The wrapper must provide a simplified API for common financial calculations:

```python
from financial_calculator import FinancialCalculator

# Initialize calculator
calc = FinancialCalculator()

# Net Present Value
npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
# Returns: 993.09 (approximately)

# Internal Rate of Return
irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
# Returns: 0.0779 (7.79%)

# Loan Payment
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
# Returns: -1073.64 (monthly payment on $200k mortgage at 5% for 30 years)

# Future Value
fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
# Returns: 13816.45 (future value of $1000/year for 10 years at 7%)

# Present Value
pv = calc.pv(rate=0.05, nper=10, pmt=-100)
# Returns: 772.17 (present value of $100/year for 10 years at 5%)
```

---

## API Specification

### `FinancialCalculator()`

Initialize the financial calculator.

**Returns**: FinancialCalculator instance

---

### `npv(rate, cashflows) -> float`

Calculate Net Present Value of cash flow series.

**Parameters**:
- `rate` (float): Discount rate per period (e.g., 0.08 for 8%)
- `cashflows` (array-like): Cash flows including initial investment
  - First element typically negative (initial investment)
  - Subsequent elements are periodic cash flows

**Returns**: float - Net Present Value

**Formula**: NPV = Σ(CF_t / (1 + r)^t) where t = 0, 1, 2, ...

**Raises**:
- `ValueError`: If cashflows is None or empty
- `ValueError`: If rate is None
- `TypeError`: If cashflows contains non-numeric values

**Example**:
```python
npv = calc.npv(rate=0.10, cashflows=[-100, 60, 60, 60])
# NPV ≈ 49.21
```

---

### `irr(cashflows) -> float`

Calculate Internal Rate of Return for cash flow series.

**Parameters**:
- `cashflows` (array-like): Cash flows including initial investment
  - Must have at least one positive and one negative value
  - First element typically negative (initial investment)

**Returns**: float - Internal Rate of Return

**Formula**: Rate r where NPV(r, cashflows) = 0

**Raises**:
- `ValueError`: If cashflows is None or empty
- `ValueError`: If cashflows has < 2 values
- `ValueError`: If IRR cannot be calculated (no sign change in cashflows)
- `TypeError`: If cashflows contains non-numeric values

**Example**:
```python
irr = calc.irr(cashflows=[-100, 60, 60, 60])
# IRR ≈ 0.3613 (36.13%)
```

---

### `mirr(cashflows, finance_rate, reinvest_rate) -> float`

Calculate Modified Internal Rate of Return.

**Parameters**:
- `cashflows` (array-like): Cash flows including initial investment
- `finance_rate` (float): Interest rate paid on negative cash flows
- `reinvest_rate` (float): Interest rate received on positive cash flows

**Returns**: float - Modified Internal Rate of Return

**Raises**:
- `ValueError`: If cashflows is None or empty
- `ValueError`: If finance_rate or reinvest_rate is None
- `TypeError`: If inputs contain non-numeric values

**Example**:
```python
mirr = calc.mirr(cashflows=[-1000, 300, 300, 300, 300],
                 finance_rate=0.10, reinvest_rate=0.12)
# MIRR ≈ 0.1032 (10.32%)
```

---

### `pmt(rate, nper, pv, fv=0, when='end') -> float`

Calculate periodic payment amount.

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Total number of payment periods
- `pv` (float): Present value (loan amount)
- `fv` (float): Future value (default: 0)
- `when` (str): When payments are due ('end' or 'begin', default: 'end')

**Returns**: float - Payment amount (negative value)

**Formula**: Standard loan payment formula

**Raises**:
- `ValueError`: If rate, nper, or pv is None
- `ValueError`: If nper < 1
- `ValueError`: If when not in ['end', 'begin']
- `TypeError`: If numeric inputs are not numbers

**Example**:
```python
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
# PMT ≈ -1073.64 (monthly payment on $200k at 5% for 30 years)
```

---

### `fv(rate, nper, pmt, pv=0, when='end') -> float`

Calculate future value.

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Total number of payment periods
- `pmt` (float): Payment amount per period
- `pv` (float): Present value (default: 0)
- `when` (str): When payments are due ('end' or 'begin', default: 'end')

**Returns**: float - Future value

**Raises**:
- `ValueError`: If rate, nper, or pmt is None
- `ValueError`: If nper < 1
- `ValueError`: If when not in ['end', 'begin']
- `TypeError`: If numeric inputs are not numbers

**Example**:
```python
fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
# FV ≈ 13816.45 (future value of $1000/year for 10 years at 7%)
```

---

### `pv(rate, nper, pmt, fv=0, when='end') -> float`

Calculate present value.

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Total number of payment periods
- `pmt` (float): Payment amount per period
- `fv` (float): Future value (default: 0)
- `when` (str): When payments are due ('end' or 'begin', default: 'end')

**Returns**: float - Present value

**Raises**:
- `ValueError`: If rate, nper, or pmt is None
- `ValueError`: If nper < 1
- `ValueError`: If when not in ['end', 'begin']
- `TypeError`: If numeric inputs are not numbers

**Example**:
```python
pv = calc.pv(rate=0.05, nper=10, pmt=-100)
# PV ≈ 772.17 (present value of $100/year for 10 years at 5%)
```

---

### `nper(rate, pmt, pv, fv=0, when='end') -> float`

Calculate number of periods.

**Parameters**:
- `rate` (float): Interest rate per period
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float): Future value (default: 0)
- `when` (str): When payments are due ('end' or 'begin', default: 'end')

**Returns**: float - Number of periods

**Raises**:
- `ValueError`: If rate, pmt, or pv is None
- `ValueError`: If when not in ['end', 'begin']
- `TypeError`: If numeric inputs are not numbers

**Example**:
```python
nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
# NPER ≈ 21.54 (months to pay off $10k loan with $500/month payments at 5%)
```

---

### `rate(nper, pmt, pv, fv=0, when='end') -> float`

Calculate interest rate per period.

**Parameters**:
- `nper` (int): Total number of payment periods
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float): Future value (default: 0)
- `when` (str): When payments are due ('end' or 'begin', default: 'end')

**Returns**: float - Interest rate per period

**Raises**:
- `ValueError`: If nper, pmt, or pv is None
- `ValueError`: If nper < 1
- `ValueError`: If when not in ['end', 'begin']
- `TypeError`: If numeric inputs are not numbers

**Example**:
```python
rate = calc.rate(nper=12, pmt=-100, pv=1200)
# RATE ≈ 0.0 (approximate rate for break-even scenario)
```

---

## Implementation Requirements

### 1. Input Validation

- Check all required parameters are provided (not None)
- Validate numeric types (int or float)
- Validate ranges (e.g., nper >= 1, rate reasonable)
- Handle array-like inputs (lists, tuples, numpy arrays)
- Validate 'when' parameter values

### 2. Error Handling

- Clear error messages for invalid inputs
- Handle numpy-financial exceptions gracefully
- Provide context in error messages (which function, which parameter)
- Document edge cases (e.g., IRR with no solution)

### 3. Type Conversion

- Accept lists, tuples, or numpy arrays for cashflows
- Convert to appropriate numpy types
- Preserve precision in calculations

### 4. Edge Cases

**NPV/IRR/MIRR**:
- Empty cashflows array
- Single value cashflows
- All positive or all negative cashflows (IRR undefined)
- Very large or very small rates

**PMT/FV/PV/NPER/RATE**:
- Zero interest rate (special handling)
- Negative periods
- Invalid 'when' values
- Extreme values that cause overflow

---

## Test Data

### Test Case 1: Basic NPV/IRR
```python
cashflows = [-1000, 300, 300, 300, 300]
rate = 0.08

npv_result = calc.npv(rate=0.08, cashflows=cashflows)
# Expected: ~993.09

irr_result = calc.irr(cashflows=cashflows)
# Expected: ~0.0779 (7.79%)
```

### Test Case 2: Mortgage Payment
```python
# $200,000 mortgage at 5% for 30 years
pmt_result = calc.pmt(rate=0.05/12, nper=360, pv=200000)
# Expected: ~-1073.64
```

### Test Case 3: Investment Growth
```python
# $1000/year for 10 years at 7%
fv_result = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
# Expected: ~13816.45
```

### Test Case 4: Edge Cases
```python
# Empty cashflows
try:
    calc.npv(rate=0.08, cashflows=[])
except ValueError:
    pass  # Expected

# Single cashflow
try:
    calc.irr(cashflows=[-1000])
except ValueError:
    pass  # Expected

# No IRR solution (all positive)
try:
    calc.irr(cashflows=[100, 200, 300])
except ValueError:
    pass  # Expected
```

---

## Success Criteria

1. **Functional**: All 8 core functions work correctly
2. **Accurate**: Results match numpy-financial within floating point precision
3. **Robust**: Handles edge cases without crashing
4. **Clean API**: Simple, consistent interface
5. **Well-documented**: Clear docstrings with examples
6. **Tested**: Strategic tests for high-risk areas (edge cases, validation)

---

## numpy-financial Specific Considerations

### Library Quirks

1. **Function signatures**: numpy-financial uses Excel-like conventions
2. **Payment sign**: Payments out are negative, receipts are positive
3. **When parameter**: 0 = 'end', 1 = 'begin' (we translate to strings)
4. **IRR convergence**: May not converge if no solution exists
5. **Rate bounds**: Extreme rates can cause numerical issues

### Wrapper Improvements

The wrapper should:
- Accept 'end'/'begin' strings instead of 0/1 for 'when' parameter
- Provide clearer error messages than raw numpy-financial
- Validate inputs before calling numpy-financial (fail fast)
- Handle lists/tuples for cashflows (auto-convert to numpy arrays)
- Document all edge cases and limitations

---

## Quality Expectations

Based on 1.610-1.612 library wrapper findings (ROBUST pattern):

- **Method 1**: 70-80/100 (functional but minimal validation)
- **Method 2**: 70-75/100 (over-engineered, 300-500 lines)
- **Method 3**: 85-90/100 (comprehensive tests, clean code)
- **Method 4**: 92-98/100 (strategic tests, optimal balance)

**Target winner**: Method 4 (Adaptive TDD)

**Expected code size**: 150-250 lines (simple API = smaller code)

---

## References

- numpy-financial Documentation: https://numpy.org/numpy-financial/
- numpy-financial GitHub: https://github.com/numpy/numpy-financial
- Excel Financial Functions: https://support.microsoft.com/en-us/office/financial-functions-reference
- spawn-solutions: S1.127 financial simulation research

---

**Status**: Specification complete
**Next**: Write PREDICTIONS.md before any implementation
