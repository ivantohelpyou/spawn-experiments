# FinancialCalculator Specification Document

**Method**: Method 2 - Specification-Driven Development
**Date**: 2025-10-24
**Experiment**: 1.623 - numpy-financial Wrapper

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Class Specification](#class-specification)
4. [Method Specifications](#method-specifications)
5. [Exception Handling](#exception-handling)
6. [Validation Rules](#validation-rules)
7. [Edge Cases](#edge-cases)
8. [Type System](#type-system)
9. [Implementation Guidelines](#implementation-guidelines)
10. [Test Strategy](#test-strategy)

---

## 1. Overview

### Purpose
Create a clean, user-friendly Python wrapper around numpy-financial library that provides:
- Simplified API with clear method names
- Comprehensive input validation
- Meaningful error messages
- Consistent behavior across all financial functions

### Design Philosophy
- **Fail Fast**: Validate inputs before calling underlying library
- **Clear Errors**: Provide context-rich error messages
- **Type Flexibility**: Accept lists, tuples, or numpy arrays for sequences
- **User-Friendly**: Use string literals ('end'/'begin') instead of numeric codes (0/1)
- **Minimal Overhead**: Thin wrapper with focused validation logic

### Target Users
- Data scientists performing financial analysis
- Financial analysts building models
- Developers integrating financial calculations into applications
- Students learning financial mathematics

---

## 2. Architecture

### Component Structure

```
FinancialCalculator
├── __init__()
├── npv(rate, cashflows) -> float
├── irr(cashflows) -> float
├── mirr(cashflows, finance_rate, reinvest_rate) -> float
├── pmt(rate, nper, pv, fv=0, when='end') -> float
├── fv(rate, nper, pmt, pv=0, when='end') -> float
├── pv(rate, nper, pmt, fv=0, when='end') -> float
├── nper(rate, pmt, pv, fv=0, when='end') -> float
└── rate(nper, pmt, pv, fv=0, when='end') -> float
```

### Dependencies
- **numpy-financial**: Core financial calculation library
- **numpy**: Array operations (transitive dependency)

### Design Patterns
- **Facade Pattern**: Simplified interface over numpy-financial
- **Stateless Service**: No instance state, all methods operate on parameters
- **Validation Chain**: Sequential validation before delegation

---

## 3. Class Specification

### FinancialCalculator

```python
class FinancialCalculator:
    """
    A user-friendly wrapper for numpy-financial library.

    Provides simplified access to common financial calculations with
    comprehensive input validation and clear error messages.

    All methods are instance methods but maintain no state. The class
    can be instantiated once and reused for multiple calculations.

    Attributes:
        None (stateless)

    Example:
        >>> calc = FinancialCalculator()
        >>> npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300])
        >>> print(f"NPV: ${npv:.2f}")
    """
```

**Constructor**:
```python
def __init__(self):
    """
    Initialize the FinancialCalculator.

    No configuration required - all parameters passed to methods.
    """
    pass
```

**State**: Stateless (no instance variables)
**Thread Safety**: Thread-safe (no shared state)
**Lifecycle**: Can be reused across multiple calculations

---

## 4. Method Specifications

### 4.1 npv(rate, cashflows) -> float

**Purpose**: Calculate Net Present Value of a series of cash flows.

**Signature**:
```python
def npv(self, rate: float, cashflows: Union[List[float], Tuple[float, ...], np.ndarray]) -> float:
```

**Parameters**:
- `rate` (float): Discount rate per period
  - Must be a numeric value (int or float)
  - Can be positive, negative, or zero
  - Typically 0.01 to 0.20 for annual rates (1% to 20%)
  - Example: 0.08 for 8% discount rate

- `cashflows` (array-like): Sequence of cash flows
  - Must contain at least 1 element
  - First element typically represents initial investment (negative)
  - Subsequent elements represent periodic returns
  - All elements must be numeric (int or float)
  - Example: [-1000, 300, 300, 300, 300]

**Returns**:
- `float`: Net Present Value
  - Positive NPV indicates profitable investment
  - Negative NPV indicates unprofitable investment
  - Zero NPV indicates break-even

**Formula**:
```
NPV = Σ(CF_t / (1 + r)^t) for t = 0, 1, 2, ..., n-1
```

**Algorithm**:
1. Validate rate is not None
2. Validate cashflows is not None and not empty
3. Convert cashflows to numpy array
4. Validate all cashflows are numeric
5. Call `npf.npv(rate, cashflows)`
6. Return result

**Validation Rules**:
- rate must not be None → ValueError
- cashflows must not be None → ValueError
- cashflows must not be empty → ValueError
- All cashflow values must be numeric → TypeError
- rate must be numeric → TypeError

**Error Messages**:
- "rate cannot be None"
- "cashflows cannot be None"
- "cashflows cannot be empty"
- "cashflows must contain numeric values only"
- "rate must be a numeric value"

**Edge Cases**:
- Single cashflow: Valid, returns the cashflow value
- All positive cashflows: Valid calculation
- All negative cashflows: Valid calculation
- Zero rate: Valid, returns sum of cashflows
- Very large rate: May cause underflow (values approach 0)

**Example**:
```python
# Investment: $1000, Returns: $300/year for 4 years, Rate: 8%
npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
# Returns: 993.09 (approximately)
```

---

### 4.2 irr(cashflows) -> float

**Purpose**: Calculate Internal Rate of Return for a series of cash flows.

**Signature**:
```python
def irr(self, cashflows: Union[List[float], Tuple[float, ...], np.ndarray]) -> float:
```

**Parameters**:
- `cashflows` (array-like): Sequence of cash flows
  - Must contain at least 2 elements
  - Must have at least one positive and one negative value
  - First element typically negative (initial investment)
  - Example: [-1000, 300, 300, 300, 300]

**Returns**:
- `float`: Internal Rate of Return (IRR)
  - Returned as decimal (e.g., 0.0779 for 7.79%)
  - Represents the discount rate where NPV = 0

**Formula**:
```
Find r where: NPV(r, cashflows) = 0
Σ(CF_t / (1 + r)^t) = 0 for t = 0, 1, 2, ..., n-1
```

**Algorithm**:
1. Validate cashflows is not None and not empty
2. Validate cashflows has at least 2 elements
3. Convert cashflows to numpy array
4. Validate all cashflows are numeric
5. Check for sign change (at least one positive and one negative)
6. Call `npf.irr(cashflows)`
7. Check if result is NaN (no solution found)
8. Return result

**Validation Rules**:
- cashflows must not be None → ValueError
- cashflows must not be empty → ValueError
- cashflows must have at least 2 elements → ValueError
- All cashflow values must be numeric → TypeError
- Must have at least one positive and one negative value → ValueError
- IRR calculation must converge → ValueError

**Error Messages**:
- "cashflows cannot be None"
- "cashflows cannot be empty"
- "cashflows must contain at least 2 values for IRR calculation"
- "cashflows must contain numeric values only"
- "cashflows must have at least one positive and one negative value"
- "IRR calculation did not converge - no solution found"

**Edge Cases**:
- All positive cashflows: Cannot calculate IRR → ValueError
- All negative cashflows: Cannot calculate IRR → ValueError
- No convergence: IRR algorithm fails → ValueError
- Multiple IRR solutions: Returns first solution found

**Example**:
```python
# Investment: $1000, Returns: $300/year for 4 years
irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
# Returns: 0.0779 (approximately 7.79%)
```

---

### 4.3 mirr(cashflows, finance_rate, reinvest_rate) -> float

**Purpose**: Calculate Modified Internal Rate of Return.

**Signature**:
```python
def mirr(self,
         cashflows: Union[List[float], Tuple[float, ...], np.ndarray],
         finance_rate: float,
         reinvest_rate: float) -> float:
```

**Parameters**:
- `cashflows` (array-like): Sequence of cash flows
  - Must contain at least 1 element
  - All elements must be numeric
  - Example: [-1000, 300, 300, 300, 300]

- `finance_rate` (float): Interest rate paid on negative cash flows (financing cost)
  - Must be numeric
  - Typically positive (e.g., 0.10 for 10%)

- `reinvest_rate` (float): Interest rate received on positive cash flows (reinvestment rate)
  - Must be numeric
  - Typically positive (e.g., 0.12 for 12%)

**Returns**:
- `float`: Modified Internal Rate of Return (MIRR)
  - More realistic than IRR as it assumes different rates for financing and reinvestment

**Formula**:
```
MIRR = (FV(positive flows, reinvest_rate) / -PV(negative flows, finance_rate))^(1/n) - 1
```

**Algorithm**:
1. Validate cashflows is not None and not empty
2. Validate finance_rate and reinvest_rate are not None
3. Convert cashflows to numpy array
4. Validate all values are numeric
5. Call `npf.mirr(cashflows, finance_rate, reinvest_rate)`
6. Return result

**Validation Rules**:
- cashflows must not be None → ValueError
- cashflows must not be empty → ValueError
- finance_rate must not be None → ValueError
- reinvest_rate must not be None → ValueError
- All numeric inputs must be numeric types → TypeError

**Error Messages**:
- "cashflows cannot be None"
- "cashflows cannot be empty"
- "finance_rate cannot be None"
- "reinvest_rate cannot be None"
- "cashflows must contain numeric values only"
- "finance_rate must be a numeric value"
- "reinvest_rate must be a numeric value"

**Edge Cases**:
- All positive cashflows: Valid (no financing needed)
- All negative cashflows: Valid (no reinvestment)
- finance_rate equals reinvest_rate: Valid, similar to IRR

**Example**:
```python
# Investment with different financing and reinvestment rates
mirr = calc.mirr(cashflows=[-1000, 300, 300, 300, 300],
                 finance_rate=0.10, reinvest_rate=0.12)
# Returns: 0.1032 (approximately 10.32%)
```

---

### 4.4 pmt(rate, nper, pv, fv=0, when='end') -> float

**Purpose**: Calculate periodic payment amount for a loan or investment.

**Signature**:
```python
def pmt(self,
        rate: float,
        nper: int,
        pv: float,
        fv: float = 0,
        when: str = 'end') -> float:
```

**Parameters**:
- `rate` (float): Interest rate per period
  - Must be numeric
  - Example: 0.05/12 for 5% annual rate paid monthly

- `nper` (int): Total number of payment periods
  - Must be numeric
  - Must be >= 1
  - Example: 360 for 30-year monthly mortgage

- `pv` (float): Present value (loan principal)
  - Must be numeric
  - Typically positive for loans
  - Example: 200000 for $200k mortgage

- `fv` (float, optional): Future value (default: 0)
  - Must be numeric
  - Target value at end of periods
  - Usually 0 for fully paid loans

- `when` (str, optional): When payments are due (default: 'end')
  - Must be 'end' or 'begin'
  - 'end' = payment at end of period (typical)
  - 'begin' = payment at beginning of period

**Returns**:
- `float`: Payment amount per period
  - Negative value (payment out)
  - Represents amount to pay each period

**Formula**:
```
PMT = PV * (r * (1 + r)^n) / ((1 + r)^n - 1)
```

**Algorithm**:
1. Validate rate, nper, pv are not None
2. Validate nper >= 1
3. Validate when in ['end', 'begin']
4. Validate all numeric types
5. Convert when to 0 (end) or 1 (begin)
6. Call `npf.pmt(rate, nper, pv, fv, when_numeric)`
7. Return result

**Validation Rules**:
- rate must not be None → ValueError
- nper must not be None → ValueError
- pv must not be None → ValueError
- nper must be >= 1 → ValueError
- when must be 'end' or 'begin' → ValueError
- All numeric inputs must be numeric types → TypeError

**Error Messages**:
- "rate cannot be None"
- "nper cannot be None"
- "pv cannot be None"
- "nper must be at least 1"
- "when must be 'end' or 'begin'"
- "rate must be a numeric value"
- "nper must be a numeric value"
- "pv must be a numeric value"
- "fv must be a numeric value"

**Edge Cases**:
- Zero rate: Special case, PMT = -PV / nper
- nper = 1: Single payment
- when = 'begin': Payment at start of period

**Example**:
```python
# $200k mortgage at 5% annual for 30 years (monthly payments)
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
# Returns: -1073.64 (approximately)
```

---

### 4.5 fv(rate, nper, pmt, pv=0, when='end') -> float

**Purpose**: Calculate future value of an investment or loan.

**Signature**:
```python
def fv(self,
       rate: float,
       nper: int,
       pmt: float,
       pv: float = 0,
       when: str = 'end') -> float:
```

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Total number of payment periods (>= 1)
- `pmt` (float): Payment amount per period
- `pv` (float, optional): Present value (default: 0)
- `when` (str, optional): When payments are due (default: 'end')

**Returns**:
- `float`: Future value at end of all periods

**Formula**:
```
FV = PV * (1 + r)^n + PMT * (((1 + r)^n - 1) / r)
```

**Algorithm**: Similar to pmt() validation, then call `npf.fv()`

**Validation Rules**: Same as pmt() for common parameters

**Example**:
```python
# Future value of $1000/year for 10 years at 7%
fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
# Returns: 13816.45 (approximately)
```

---

### 4.6 pv(rate, nper, pmt, fv=0, when='end') -> float

**Purpose**: Calculate present value of a future cash flow stream.

**Signature**:
```python
def pv(self,
       rate: float,
       nper: int,
       pmt: float,
       fv: float = 0,
       when: str = 'end') -> float:
```

**Parameters**:
- `rate` (float): Interest rate per period
- `nper` (int): Total number of payment periods (>= 1)
- `pmt` (float): Payment amount per period
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): When payments are due (default: 'end')

**Returns**:
- `float`: Present value

**Formula**:
```
PV = FV / (1 + r)^n + PMT * ((1 - (1 + r)^-n) / r)
```

**Algorithm**: Similar to pmt() validation, then call `npf.pv()`

**Validation Rules**: Same as pmt() for common parameters

**Example**:
```python
# Present value of $100/year for 10 years at 5%
pv = calc.pv(rate=0.05, nper=10, pmt=-100)
# Returns: 772.17 (approximately)
```

---

### 4.7 nper(rate, pmt, pv, fv=0, when='end') -> float

**Purpose**: Calculate number of periods required to reach future value.

**Signature**:
```python
def nper(self,
         rate: float,
         pmt: float,
         pv: float,
         fv: float = 0,
         when: str = 'end') -> float:
```

**Parameters**:
- `rate` (float): Interest rate per period
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): When payments are due (default: 'end')

**Returns**:
- `float`: Number of periods (may be fractional)

**Formula**:
```
NPER = log((PMT - FV*r) / (PMT + PV*r)) / log(1 + r)
```

**Algorithm**: Similar to pmt() validation (except no nper >= 1 check), then call `npf.nper()`

**Validation Rules**:
- rate must not be None → ValueError
- pmt must not be None → ValueError
- pv must not be None → ValueError
- when must be 'end' or 'begin' → ValueError
- All numeric inputs must be numeric types → TypeError

**Example**:
```python
# Months to pay off $10k loan with $500/month at 5% annual
nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
# Returns: 21.54 (approximately 21.54 months)
```

---

### 4.8 rate(nper, pmt, pv, fv=0, when='end') -> float

**Purpose**: Calculate interest rate per period.

**Signature**:
```python
def rate(self,
         nper: int,
         pmt: float,
         pv: float,
         fv: float = 0,
         when: str = 'end') -> float:
```

**Parameters**:
- `nper` (int): Total number of payment periods (>= 1)
- `pmt` (float): Payment amount per period
- `pv` (float): Present value
- `fv` (float, optional): Future value (default: 0)
- `when` (str, optional): When payments are due (default: 'end')

**Returns**:
- `float`: Interest rate per period (as decimal)

**Formula**: Iterative solution (no closed form)

**Algorithm**: Similar to pmt() validation, then call `npf.rate()`

**Validation Rules**: Same as pmt() for common parameters

**Example**:
```python
# Rate for 12-month loan of $1200 with $100/month payments
rate = calc.rate(nper=12, pmt=-100, pv=1200)
# Returns: ~0.0 (approximately 0% for break-even)
```

---

## 5. Exception Handling

### Exception Hierarchy

```
ValueError
├── None parameter errors
├── Empty collection errors
├── Range validation errors
└── Calculation convergence errors

TypeError
├── Non-numeric parameter errors
└── Invalid array element errors
```

### ValueError Cases

**Raised When**:
- Required parameter is None
- Collection is empty
- Numeric value out of valid range (e.g., nper < 1)
- Invalid enum value (e.g., when not in ['end', 'begin'])
- Calculation does not converge (IRR)
- Business rule violation (e.g., all positive cashflows for IRR)

**Message Format**:
```python
raise ValueError(f"{parameter_name} {constraint_description}")
```

**Examples**:
```python
raise ValueError("rate cannot be None")
raise ValueError("nper must be at least 1")
raise ValueError("when must be 'end' or 'begin'")
raise ValueError("IRR calculation did not converge - no solution found")
```

### TypeError Cases

**Raised When**:
- Parameter is not numeric when numeric expected
- Cashflow array contains non-numeric values

**Message Format**:
```python
raise TypeError(f"{parameter_name} must be {type_description}")
```

**Examples**:
```python
raise TypeError("rate must be a numeric value")
raise TypeError("cashflows must contain numeric values only")
```

### Underlying Library Exceptions

**Strategy**: Catch and re-raise with context

**Implementation**:
```python
try:
    result = npf.irr(cashflows)
    if np.isnan(result):
        raise ValueError("IRR calculation did not converge - no solution found")
    return result
except Exception as e:
    # Re-raise with additional context if needed
    raise
```

---

## 6. Validation Rules

### Validation Sequence

For each method, validate in this order:
1. **Null checks**: Ensure required parameters are not None
2. **Type checks**: Ensure parameters are correct types
3. **Range checks**: Ensure numeric values in valid ranges
4. **Business rules**: Ensure logical consistency (e.g., sign changes for IRR)

### Common Validations

#### Numeric Parameter Validation

```python
def _validate_numeric(self, value, param_name):
    """Validate parameter is numeric (int or float)."""
    if value is None:
        raise ValueError(f"{param_name} cannot be None")
    if not isinstance(value, (int, float, np.number)):
        raise TypeError(f"{param_name} must be a numeric value")
```

#### Array Parameter Validation

```python
def _validate_cashflows(self, cashflows, param_name="cashflows"):
    """Validate cashflows array."""
    if cashflows is None:
        raise ValueError(f"{param_name} cannot be None")
    if len(cashflows) == 0:
        raise ValueError(f"{param_name} cannot be empty")

    # Convert to numpy array for validation
    try:
        arr = np.asarray(cashflows, dtype=float)
    except (ValueError, TypeError):
        raise TypeError(f"{param_name} must contain numeric values only")

    return arr
```

#### When Parameter Validation

```python
def _validate_when(self, when):
    """Validate and convert 'when' parameter."""
    if when not in ['end', 'begin']:
        raise ValueError("when must be 'end' or 'begin'")
    return 0 if when == 'end' else 1
```

#### Period Count Validation

```python
def _validate_nper(self, nper):
    """Validate nper is at least 1."""
    if nper is None:
        raise ValueError("nper cannot be None")
    if not isinstance(nper, (int, float, np.number)):
        raise TypeError("nper must be a numeric value")
    if nper < 1:
        raise ValueError("nper must be at least 1")
```

### Method-Specific Validations

#### IRR-Specific

```python
# Check for sign change
if not (np.any(cashflows > 0) and np.any(cashflows < 0)):
    raise ValueError("cashflows must have at least one positive and one negative value")

# Check for convergence
result = npf.irr(cashflows)
if np.isnan(result):
    raise ValueError("IRR calculation did not converge - no solution found")
```

---

## 7. Edge Cases

### NPV Edge Cases

| Case | Input | Expected Behavior |
|------|-------|-------------------|
| Single cashflow | `[-1000]` | Returns -1000 |
| All positive | `[100, 200, 300]` | Valid calculation |
| All negative | `[-100, -200, -300]` | Valid calculation |
| Zero rate | `rate=0` | Returns sum of cashflows |
| Large rate | `rate=10.0` | May underflow to near-zero |

### IRR Edge Cases

| Case | Input | Expected Behavior |
|------|-------|-------------------|
| Too few values | `[-1000]` | ValueError: need at least 2 |
| All positive | `[100, 200, 300]` | ValueError: no sign change |
| All negative | `[-100, -200, -300]` | ValueError: no sign change |
| No convergence | Unusual cashflow pattern | ValueError: did not converge |
| Multiple solutions | Special cashflow patterns | Returns first found |

### Payment Function Edge Cases

| Case | Input | Expected Behavior |
|------|-------|-------------------|
| Zero rate | `rate=0` | Special formula: -PV/nper |
| Single period | `nper=1` | Valid: single payment |
| Begin vs End | `when='begin'` | Earlier payment timing |
| Negative nper | `nper=-5` | ValueError: must be >= 1 |

### MIRR Edge Cases

| Case | Input | Expected Behavior |
|------|-------|-------------------|
| Equal rates | `finance_rate == reinvest_rate` | Valid, similar to IRR |
| All positive flows | No negative cashflows | Valid calculation |
| All negative flows | No positive cashflows | Valid calculation |

---

## 8. Type System

### Input Types

**Numeric Parameters** (rate, nper, pv, fv, pmt, finance_rate, reinvest_rate):
- Accept: `int`, `float`, `numpy.number`
- Reject: `str`, `bool`, `None` (except optional params), `complex`

**Array Parameters** (cashflows):
- Accept: `list`, `tuple`, `numpy.ndarray`
- Element types: `int`, `float`, `numpy.number`
- Reject: Non-numeric elements, empty sequences

**Enum Parameters** (when):
- Accept: `'end'`, `'begin'` (strings only)
- Reject: `0`, `1`, other strings

### Output Types

**All Methods**: Return `float` (Python float or numpy.float64)

### Type Conversion

```python
# Cashflows: Convert to numpy array
cashflows_array = np.asarray(cashflows, dtype=float)

# When: Convert string to numeric
when_numeric = 0 if when == 'end' else 1

# Rate/nper/pv/fv/pmt: Use as-is (numpy-financial handles)
```

---

## 9. Implementation Guidelines

### Code Organization

```python
# financial_calculator.py

import numpy as np
import numpy_financial as npf

class FinancialCalculator:
    """Main class docstring"""

    def __init__(self):
        """Constructor"""
        pass

    # Cash flow methods
    def npv(self, rate, cashflows):
        """NPV implementation"""
        pass

    def irr(self, cashflows):
        """IRR implementation"""
        pass

    def mirr(self, cashflows, finance_rate, reinvest_rate):
        """MIRR implementation"""
        pass

    # Time value of money methods
    def pmt(self, rate, nper, pv, fv=0, when='end'):
        """PMT implementation"""
        pass

    def fv(self, rate, nper, pmt, pv=0, when='end'):
        """FV implementation"""
        pass

    def pv(self, rate, nper, pmt, fv=0, when='end'):
        """PV implementation"""
        pass

    def nper(self, rate, pmt, pv, fv=0, when='end'):
        """NPER implementation"""
        pass

    def rate(self, nper, pmt, pv, fv=0, when='end'):
        """RATE implementation"""
        pass
```

### Implementation Pattern

Each method follows this pattern:

```python
def method_name(self, param1, param2, ...):
    """Docstring with full specification"""

    # 1. Validate required parameters (None checks)
    if param1 is None:
        raise ValueError("param1 cannot be None")

    # 2. Validate types
    if not isinstance(param1, (int, float)):
        raise TypeError("param1 must be a numeric value")

    # 3. Validate ranges and business rules
    if param1 < 0:
        raise ValueError("param1 must be non-negative")

    # 4. Convert types if needed
    converted_value = np.asarray(param1)

    # 5. Call numpy-financial function
    result = npf.function_name(converted_value, ...)

    # 6. Validate result (e.g., check for NaN)
    if np.isnan(result):
        raise ValueError("Calculation did not converge")

    # 7. Return result
    return result
```

### Code Style

- **Docstrings**: Google-style with Args, Returns, Raises sections
- **Line Length**: Max 88 characters (Black formatter)
- **Type Hints**: Use in signatures where helpful
- **Error Messages**: Clear, specific, actionable
- **Comments**: Only for non-obvious logic

### Performance Considerations

- **Minimal Overhead**: Validation should be fast (<1ms)
- **No Caching**: Stateless design, no memoization
- **Direct Delegation**: Call numpy-financial directly after validation
- **Array Conversion**: Convert lists to numpy arrays only once

---

## 10. Test Strategy

### Test Categories

#### 1. Happy Path Tests (30% of tests)
- Valid inputs with expected outputs
- Typical use cases from documentation
- Verify calculations match numpy-financial

#### 2. Edge Case Tests (40% of tests)
- Boundary values (zero rates, single periods)
- Special cases (all positive/negative cashflows)
- Unusual but valid inputs

#### 3. Error Case Tests (30% of tests)
- None parameters
- Invalid types (strings, booleans)
- Invalid ranges (negative nper)
- Business rule violations (IRR with no sign change)

### Test Structure

```python
# test_financial_calculator.py

import pytest
import numpy as np
from financial_calculator import FinancialCalculator

class TestNPV:
    """Tests for NPV calculation"""

    def test_basic_npv(self):
        """Test basic NPV calculation"""
        pass

    def test_npv_zero_rate(self):
        """Test NPV with zero discount rate"""
        pass

    def test_npv_none_rate(self):
        """Test NPV with None rate raises ValueError"""
        pass

    # ... more tests

class TestIRR:
    """Tests for IRR calculation"""
    pass

# ... more test classes
```

### Test Data

**NPV Test Cases**:
```python
# Basic
rate=0.08, cashflows=[-1000, 300, 300, 300, 300] → 993.09

# Zero rate
rate=0.0, cashflows=[-1000, 300, 300, 300, 300] → 200.0

# Single cashflow
rate=0.08, cashflows=[-1000] → -1000.0
```

**IRR Test Cases**:
```python
# Basic
cashflows=[-1000, 300, 300, 300, 300] → 0.0779

# All positive (error)
cashflows=[100, 200, 300] → ValueError

# Too few values (error)
cashflows=[-1000] → ValueError
```

**PMT Test Cases**:
```python
# Mortgage
rate=0.05/12, nper=360, pv=200000 → -1073.64

# Single period
rate=0.05, nper=1, pv=1000 → -1050.0

# Zero rate
rate=0.0, nper=12, pv=1200 → -100.0
```

### Assertion Strategy

```python
# Use pytest.approx for floating point
assert result == pytest.approx(expected, rel=1e-2)

# Use pytest.raises for exceptions
with pytest.raises(ValueError, match="cannot be None"):
    calc.npv(rate=None, cashflows=[100, 200])

# Use pytest.raises for TypeError
with pytest.raises(TypeError, match="must be a numeric value"):
    calc.npv(rate="invalid", cashflows=[100, 200])
```

### Coverage Goals

- **Line Coverage**: 95%+
- **Branch Coverage**: 90%+
- **Edge Case Coverage**: 100% of documented edge cases
- **Error Path Coverage**: 100% of documented error conditions

---

## Implementation Checklist

- [ ] Create `financial_calculator.py` with FinancialCalculator class
- [ ] Implement `__init__()` method
- [ ] Implement `npv()` with full validation
- [ ] Implement `irr()` with convergence check
- [ ] Implement `mirr()` with dual rate handling
- [ ] Implement `pmt()` with when parameter conversion
- [ ] Implement `fv()` with full validation
- [ ] Implement `pv()` with full validation
- [ ] Implement `nper()` with full validation
- [ ] Implement `rate()` with full validation
- [ ] Add comprehensive docstrings to all methods
- [ ] Create `test_financial_calculator.py`
- [ ] Write tests for each method (happy path, edge cases, errors)
- [ ] Verify all tests pass
- [ ] Create `README.md` with usage examples
- [ ] Document installation instructions
- [ ] Document all 8 core methods with examples

---

## Success Criteria

1. **Completeness**: All 8 methods implemented per specification
2. **Correctness**: All calculations match numpy-financial
3. **Robustness**: All edge cases handled gracefully
4. **Clarity**: Clear error messages for all failure modes
5. **Documentation**: Complete docstrings and README
6. **Testing**: Comprehensive test coverage (95%+)
7. **Usability**: Simple, consistent API
8. **Maintainability**: Clean, readable code (<250 lines)

---

**Specification Version**: 1.0
**Status**: Complete - Ready for Implementation
