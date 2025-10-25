# Skill: create-comparison-test

Generate a side-by-side comparison test for all 4 methodology implementations.

## Usage

```
/create-comparison-test <experiment-id>
```

**Example**: `/create-comparison-test 1.625`

## What This Skill Does

Creates a `test_all_methods.py` script that:
- Compares all 4 implementations side-by-side
- Tests identical inputs across all methods
- Validates output consistency
- Measures performance
- Tests error handling
- Uses `uv` for zero-setup execution (PEP 723)

## Instructions

When this skill is invoked:

1. **Read experiment context**:
   - Read `experiments/{id}/TASK_SPECIFICATION.md`
   - Identify the main module name (e.g., `financial_calculator`, `text_classifier`)
   - Identify core functions to test
   - Identify required dependencies (libraries)

2. **Determine test cases**:
   - Extract example use cases from TASK_SPECIFICATION.md
   - Identify expected outputs (if specified)
   - Identify error cases to test
   - Note any edge cases

3. **Determine dependencies**:
   - Check what library is being wrapped (e.g., numpy-financial, Prophet, XGBoost)
   - List all required dependencies for inline script metadata

4. **Create test_all_methods.py**:

   **Template**:
   ```python
   #!/usr/bin/env -S uv run --with {dependencies} python3
   # /// script
   # dependencies = [{dependency_list}]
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

   # Import all 4 implementations using importlib
   import importlib.util

   def load_module(path, name):
       spec = importlib.util.spec_from_file_location(name, path)
       module = importlib.util.module_from_spec(spec)
       spec.loader.exec_module(module)
       return module

   m1 = load_module(methods_dir / "method-1/{main_module}.py", "m1")
   m2 = load_module(methods_dir / "method-2/{main_module}.py", "m2")
   m3 = load_module(methods_dir / "method-3/{main_module}.py", "m3")
   m4 = load_module(methods_dir / "method-4/{main_module}.py", "m4")

   {ClassName}1 = m1.{ClassName}
   {ClassName}2 = m2.{ClassName}
   {ClassName}3 = m3.{ClassName}
   {ClassName}4 = m4.{ClassName}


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

       for method_num, obj_class in enumerate([{ClassName}1, {ClassName}2, {ClassName}3, {ClassName}4], 1):
           obj = obj_class()
           method_name = f"Method {method_num}"

           try:
               start = time.perf_counter()
               func = getattr(obj, func_name)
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
                   if isinstance(result, (int, float)) and isinstance(expected, (int, float)):
                       if abs(result - expected) < (10 ** -precision):
                           status = "✓"
                       else:
                           status = f"✗ (diff: {abs(result - expected):.4f})"
                   elif result != expected:
                       status = "✗"

               print(f"{method_name:<12} {result_str:<20} {timing:<12.4f} {status}")

       # Check consistency across methods
       if len(results) > 1:
           values = list(results.values())

           # For numeric results
           if all(isinstance(v, (int, float)) for v in values):
               all_close = all(abs(values[0] - v) < 0.01 for v in values[1:])
               print()
               if all_close:
                   print("✓ All methods agree (within 0.01)")
               else:
                   print("⚠ Methods have different results:")
                   for method_name, result in results.items():
                       print(f"  {method_name}: {format_result(result, 4)}")
           else:
               # For non-numeric results
               all_equal = all(v == values[0] for v in values[1:])
               print()
               if all_equal:
                   print("✓ All methods agree")
               else:
                   print("⚠ Methods have different results:")
                   for method_name, result in results.items():
                       print(f"  {method_name}: {result}")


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

       for method_num, obj_class in enumerate([{ClassName}1, {ClassName}2, {ClassName}3, {ClassName}4], 1):
           obj = obj_class()
           method_name = f"Method {method_num}"

           try:
               func = getattr(obj, func_name)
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
       print(f" Experiment {id} - {description}")
       print("=" * 80)

       # TODO: Add test cases here
       # Example:
       # test_case(
       #     "Test Name",
       #     "function_name",
       #     {"arg1": value1, "arg2": value2},
       #     expected=expected_value,
       #     precision=2
       # )

       {test_cases}

       print("\n" + "=" * 80)
       print(" ERROR HANDLING TESTS")
       print("=" * 80)

       # TODO: Add error test cases here
       # Example:
       # test_error_case(
       #     "Error Test Name",
       #     "function_name",
       #     {"arg1": invalid_value},
       #     "ValueError"
       # )

       {error_test_cases}

       print("\n" + "=" * 80)
       print(" PERFORMANCE SUMMARY")
       print("=" * 80)

       print("""
   All 4 implementations should:
   ✓ Produce identical results (within floating-point precision)
   ✓ Handle errors consistently
   ✓ Execute efficiently
   ✓ Support all required functions

   Methodology Differences:
   - Method 1: Minimal validation, basic implementation
   - Method 2: Comprehensive documentation, may be verbose
   - Method 3: TDD-driven, well-tested
   - Method 4: Adaptive TDD, strategic testing

   Expected: All methods functionally equivalent, Method 4 best overall quality
   """)


   if __name__ == "__main__":
       main()
   ```

5. **Generate test cases from TASK_SPECIFICATION.md**:

   For each example in the spec, create:
   ```python
   test_case(
       "{Description}",
       "{function_name}",
       {args_dict},
       expected={expected_value},
       precision={precision}
   )
   ```

6. **Generate error test cases**:

   For each error case in spec:
   ```python
   test_error_case(
       "{Error Description}",
       "{function_name}",
       {invalid_args},
       "{ExpectedErrorType}"
   )
   ```

7. **Write the file**:
   - Save to `experiments/{id}/test_all_methods.py`
   - Make executable: `chmod +x test_all_methods.py`

8. **Test the test**:
   - Run: `uv run test_all_methods.py`
   - Verify all 4 methods load successfully
   - Verify test cases execute

9. **Output summary**:
   ```
   ✓ Created test_all_methods.py
   ✓ Added {n} functional test cases
   ✓ Added {n} error test cases
   ✓ Configured for uv (zero-setup execution)

   Dependencies: {list}

   Usage:
     cd experiments/{id}
     uv run test_all_methods.py

   Or from anywhere:
     uv run experiments/{id}/test_all_methods.py

   Next steps:
   1. Review generated test cases
   2. Add more test cases if needed
   3. Run the tests
   4. Commit: git add test_all_methods.py
   ```

## Template Patterns

### For Library Wrappers
```python
# Dependencies: ["library-name"]
# Test pattern: Compare wrapper outputs to expected library behavior
# Focus: Identical results across all wrappers
```

### For LLM Integration
```python
# Dependencies: ["ollama", "other-llm-libs"]
# Test pattern: Compare LLM outputs (may vary)
# Focus: All methods produce valid outputs, not necessarily identical
```

### For Validators
```python
# Dependencies: [] (usually no extra deps)
# Test pattern: True/false validation results
# Focus: Identical validation logic
```

### For Calculators/Tools
```python
# Dependencies: ["numpy", "pandas", etc.]
# Test pattern: Numeric output comparison
# Focus: Results within tolerance
```

## Important Notes

- **Always use `uv` inline script metadata** (PEP 723)
- Include all required dependencies
- Use `importlib.util` to load modules (avoids sys.path issues)
- Make tests independent (no shared state between test cases)
- Use appropriate precision for numeric comparisons
- Test both success and error cases
- Make executable (`chmod +x`)

## Integration with Other Skills

Works well with:
- `/run-experiment` - Create comparison test after running experiment
- `/evaluate-experiment` - Use test results in evaluation
- Can be created automatically at experiment start if desired

## Example Dependencies List

**Library wrappers**:
```python
# dependencies = ["numpy-financial"]  # Financial
# dependencies = ["prophet"]          # Time series
# dependencies = ["xgboost", "scikit-learn"]  # ML
# dependencies = ["fasttext"]         # Text processing
```

**LLM integration**:
```python
# dependencies = ["ollama"]  # If using ollama
# dependencies = []          # If using subprocess for ollama
```

**Data processing**:
```python
# dependencies = ["pandas", "numpy"]
# dependencies = ["salabim"]  # Simulation
```
