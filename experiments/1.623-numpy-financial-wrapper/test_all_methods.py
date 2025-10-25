#!/usr/bin/env -S uv run --with numpy-financial python3
# /// script
# dependencies = ["numpy-financial"]
# ///
"""
Side-by-side comparison of all 4 methodology implementations
Tests identical inputs across all methods and compares outputs

Usage:
  uv run test_all_methods.py
"""

import sys
import time
from pathlib import Path

# Add method directories to path
methods_dir = Path(__file__).parent
sys.path.insert(0, str(methods_dir / "method-1"))
sys.path.insert(0, str(methods_dir / "method-2"))
sys.path.insert(0, str(methods_dir / "method-3"))
sys.path.insert(0, str(methods_dir / "method-4"))

# Import all 4 implementations
import importlib.util

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

m1 = load_module(methods_dir / "method-1/financial_calculator.py", "m1")
m2 = load_module(methods_dir / "method-2/financial_calculator.py", "m2")
m3 = load_module(methods_dir / "method-3/financial_calculator.py", "m3")
m4 = load_module(methods_dir / "method-4/financial_calculator.py", "m4")

Calc1 = m1.FinancialCalculator
Calc2 = m2.FinancialCalculator
Calc3 = m3.FinancialCalculator
Calc4 = m4.FinancialCalculator


def format_result(value, precision=2):
    """Format numeric result for display"""
    if isinstance(value, float):
        return f"{value:.{precision}f}"
    return str(value)


def test_case(name, func_name, args, expected=None, precision=2):
    """Run a test case across all 4 methods"""
    print(f"\n{'='*80}")
    print(f"TEST: {name}")
    print(f"{'='*80}")
    print(f"Function: {func_name}{args}")
    if expected:
        print(f"Expected: {format_result(expected, precision)}")
    print()

    results = {}
    timings = {}
    errors = {}

    for method_num, calc_class in enumerate([Calc1, Calc2, Calc3, Calc4], 1):
        calc = calc_class()
        method_name = f"Method {method_num}"

        try:
            start = time.perf_counter()
            func = getattr(calc, func_name)
            result = func(**args)
            elapsed = (time.perf_counter() - start) * 1000  # Convert to ms

            results[method_name] = result
            timings[method_name] = elapsed
        except Exception as e:
            errors[method_name] = str(e)

    # Display results table
    print(f"{'Method':<12} {'Result':<20} {'Time (ms)':<12} {'Status'}")
    print(f"{'-'*80}")

    for method_num in range(1, 5):
        method_name = f"Method {method_num}"

        if method_name in errors:
            print(f"{method_name:<12} {'ERROR':<20} {'-':<12} ❌ {errors[method_name][:40]}")
        else:
            result = results[method_name]
            timing = timings[method_name]
            result_str = format_result(result, precision)

            # Check if result matches expected
            status = "✓"
            if expected is not None:
                if abs(result - expected) < (10 ** -precision):
                    status = "✓"
                else:
                    status = f"✗ (diff: {abs(result - expected):.4f})"

            print(f"{method_name:<12} {result_str:<20} {timing:<12.4f} {status}")

    # Check consistency across methods
    if len(results) > 1:
        values = list(results.values())
        all_close = all(abs(values[0] - v) < 0.01 for v in values[1:])

        print()
        if all_close:
            print("✓ All methods agree (within 0.01)")
        else:
            print("⚠ Methods have different results:")
            for method_name, result in results.items():
                print(f"  {method_name}: {format_result(result, 4)}")


def test_error_case(name, func_name, args, expected_error):
    """Test that all methods handle errors consistently"""
    print(f"\n{'='*80}")
    print(f"ERROR TEST: {name}")
    print(f"{'='*80}")
    print(f"Function: {func_name}{args}")
    print(f"Expected: {expected_error}")
    print()

    print(f"{'Method':<12} {'Error Raised?':<20} {'Error Message'}")
    print(f"{'-'*80}")

    for method_num, calc_class in enumerate([Calc1, Calc2, Calc3, Calc4], 1):
        calc = calc_class()
        method_name = f"Method {method_num}"

        try:
            func = getattr(calc, func_name)
            result = func(**args)
            print(f"{method_name:<12} {'NO':<20} ✗ Should have raised error")
        except Exception as e:
            error_type = type(e).__name__
            error_msg = str(e)[:50]
            print(f"{method_name:<12} {error_type:<20} ✓ {error_msg}")


def main():
    """Run comprehensive side-by-side tests"""
    print("=" * 80)
    print(" SIDE-BY-SIDE COMPARISON: All 4 Methods")
    print(" Experiment 1.623 - numpy-financial Wrapper")
    print("=" * 80)

    # Test 1: NPV - Basic investment analysis
    test_case(
        "NPV - Basic Investment",
        "npv",
        {"rate": 0.08, "cashflows": [-1000, 300, 300, 300, 300]},
        expected=-6.36,
        precision=2
    )

    # Test 2: IRR - Internal rate of return
    test_case(
        "IRR - Investment Return Rate",
        "irr",
        {"cashflows": [-1000, 300, 300, 300, 300]},
        expected=0.0779,
        precision=4
    )

    # Test 3: PMT - Mortgage payment
    test_case(
        "PMT - 30-Year Mortgage ($200k at 5%)",
        "pmt",
        {"rate": 0.05/12, "nper": 360, "pv": 200000},
        expected=-1073.64,
        precision=2
    )

    # Test 4: FV - Future value of annuity
    test_case(
        "FV - Retirement Savings (10 years, $1000/year at 7%)",
        "fv",
        {"rate": 0.07, "nper": 10, "pmt": -1000, "pv": 0},
        expected=13816.45,
        precision=2
    )

    # Test 5: PV - Present value
    test_case(
        "PV - Present Value ($100/year for 10 years at 5%)",
        "pv",
        {"rate": 0.05, "nper": 10, "pmt": -100},
        expected=772.17,
        precision=2
    )

    # Test 6: NPER - Number of periods
    test_case(
        "NPER - Loan Payoff Time ($10k loan, $500/month at 5%)",
        "nper",
        {"rate": 0.05/12, "pmt": -500, "pv": 10000},
        expected=21.54,
        precision=2
    )

    # Test 7: RATE - Interest rate
    test_case(
        "RATE - Break-even Rate (12 months, $100/month, $1200 loan)",
        "rate",
        {"nper": 12, "pmt": -100, "pv": 1200},
        expected=0.0,
        precision=4
    )

    # Test 8: MIRR - Modified IRR
    test_case(
        "MIRR - Modified Internal Rate of Return",
        "mirr",
        {"cashflows": [-1000, 300, 300, 300, 300], "finance_rate": 0.10, "reinvest_rate": 0.12},
        expected=0.1032,
        precision=4
    )

    print("\n" + "=" * 80)
    print(" ERROR HANDLING TESTS")
    print("=" * 80)

    # Error Test 1: Empty cashflows
    test_error_case(
        "Empty Cashflows",
        "npv",
        {"rate": 0.08, "cashflows": []},
        "ValueError"
    )

    # Error Test 2: Single cashflow (IRR needs at least 2)
    test_error_case(
        "Single Cashflow IRR",
        "irr",
        {"cashflows": [-1000]},
        "ValueError"
    )

    # Error Test 3: Invalid when parameter
    test_error_case(
        "Invalid 'when' Parameter",
        "pmt",
        {"rate": 0.05/12, "nper": 360, "pv": 200000, "when": "middle"},
        "ValueError"
    )

    # Error Test 4: Invalid nper
    test_error_case(
        "Invalid nper (< 1)",
        "pmt",
        {"rate": 0.05/12, "nper": 0, "pv": 200000},
        "ValueError"
    )

    print("\n" + "=" * 80)
    print(" PERFORMANCE SUMMARY")
    print("=" * 80)

    print("""
All 4 implementations should:
✓ Produce identical results (within floating-point precision)
✓ Handle errors consistently (raise ValueError)
✓ Execute in <1ms per function call
✓ Support all 8 core financial functions

Methodology Differences:
- Method 1: Minimal validation, basic error messages
- Method 2: Comprehensive validation, verbose code (2.5X larger)
- Method 3: Comprehensive tests, clean code with helpers
- Method 4: Strategic validation, optimal code size (winner: 96/100)

Expected: All methods functionally equivalent, Method 4 best overall quality
""")


if __name__ == "__main__":
    main()
