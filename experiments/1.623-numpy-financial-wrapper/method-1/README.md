# Financial Calculator - Method 1 (Immediate Implementation)

Simple wrapper for numpy-financial functions.

## Installation

```bash
pip install numpy-financial
```

## Usage

```python
from financial_calculator import FinancialCalculator

# Initialize calculator
calc = FinancialCalculator()

# Net Present Value
npv = calc.npv(rate=0.08, cashflows=[-1000, 300, 300, 300, 300])
print(f"NPV: ${npv:.2f}")

# Internal Rate of Return
irr = calc.irr(cashflows=[-1000, 300, 300, 300, 300])
print(f"IRR: {irr*100:.2f}%")

# Loan Payment (30-year mortgage)
pmt = calc.pmt(rate=0.05/12, nper=360, pv=200000)
print(f"Monthly Payment: ${-pmt:.2f}")

# Future Value
fv = calc.fv(rate=0.07, nper=10, pmt=-1000, pv=0)
print(f"Future Value: ${fv:.2f}")

# Present Value
pv = calc.pv(rate=0.05, nper=10, pmt=-100)
print(f"Present Value: ${pv:.2f}")

# Number of Periods
nper = calc.nper(rate=0.05/12, pmt=-500, pv=10000)
print(f"Periods: {nper:.2f}")

# Interest Rate
rate = calc.rate(nper=12, pmt=-100, pv=1200)
print(f"Rate: {rate*100:.2f}%")

# Modified IRR
mirr = calc.mirr(cashflows=[-1000, 300, 300, 300, 300],
                 finance_rate=0.10, reinvest_rate=0.12)
print(f"MIRR: {mirr*100:.2f}%")
```

## Functions

- **npv(rate, cashflows)** - Net Present Value
- **irr(cashflows)** - Internal Rate of Return
- **mirr(cashflows, finance_rate, reinvest_rate)** - Modified IRR
- **pmt(rate, nper, pv, fv=0, when='end')** - Payment amount
- **fv(rate, nper, pmt, pv=0, when='end')** - Future value
- **pv(rate, nper, pmt, fv=0, when='end')** - Present value
- **nper(rate, pmt, pv, fv=0, when='end')** - Number of periods
- **rate(nper, pmt, pv, fv=0, when='end')** - Interest rate

## Testing

```bash
pytest test_financial_calculator.py -v
```

## Method 1 Approach

Fast and simple implementation:
- Direct wrapper around numpy-financial
- Basic error handling
- Minimal validation
- Quick to implement
- Good for prototyping
