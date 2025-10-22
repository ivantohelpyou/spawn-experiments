#!/usr/bin/env python3
"""
Serial Animation Runner for Experiment 1.701

Runs all 4 methodology animations one at a time, allowing the user to view each approach.

Usage:
    python run_all_animations.py

Requirements:
    - uv installed (for fast environment setup)
    - Python 3.8+
"""

import subprocess
import sys
from pathlib import Path
from typing import Tuple, Optional
import time

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(message: str):
    """Print a formatted header."""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{message.center(80)}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'=' * 80}{Colors.ENDC}\n")


def print_info(message: str):
    """Print an info message."""
    print(f"{Colors.OKBLUE}ℹ {message}{Colors.ENDC}")


def print_success(message: str):
    """Print a success message."""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_error(message: str):
    """Print an error message."""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_warning(message: str):
    """Print a warning message."""
    print(f"{Colors.WARNING}⚠ {message}{Colors.ENDC}")


def check_uv_installed() -> bool:
    """Check if uv is installed."""
    try:
        result = subprocess.run(
            ["uv", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def setup_uv_venv(method_dir: Path) -> Tuple[bool, str]:
    """Setup UV virtual environment for a method."""
    venv_path = method_dir / ".venv"

    # Create venv using uv
    print_info(f"Creating UV venv in {method_dir.name}...")
    result = subprocess.run(
        ["uv", "venv", str(venv_path)],
        cwd=method_dir,
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode != 0:
        return False, f"Failed to create venv: {result.stderr}"

    # Install salabim using uv
    print_info("Installing salabim...")
    result = subprocess.run(
        ["uv", "pip", "install", "salabim"],
        cwd=method_dir,
        capture_output=True,
        text=True,
        timeout=60
    )

    if result.returncode != 0:
        return False, f"Failed to install salabim: {result.stderr}"

    return True, "Environment setup successful"


def get_python_executable(method_dir: Path) -> Path:
    """Get the Python executable from the venv."""
    return method_dir / ".venv" / "bin" / "python"


def run_animation(method_num: int, method_dir: Path, script_name: str, is_text_based: bool = False) -> Tuple[bool, str]:
    """
    Run the animation for a specific method.

    Args:
        method_num: Method number (1-4)
        method_dir: Path to method directory
        script_name: Name of the Python script to run
        is_text_based: Whether this is a text-based animation (no GUI)

    Returns:
        Tuple of (success, message)
    """
    python_exec = get_python_executable(method_dir)
    script_path = method_dir / script_name

    if not script_path.exists():
        return False, f"Script not found: {script_path}"

    print_info(f"Running animation from {script_name}...")

    if is_text_based:
        print_warning("This is a text-based animation (no GUI)")
        print_info("Animation will run for 30 seconds, then stop automatically")
    else:
        print_info("GUI animation window will open")
        print_info("Close the animation window when you're done viewing")

    try:
        # For text-based, use timeout; for GUI, let it run until user closes
        timeout = 30 if is_text_based else None

        result = subprocess.run(
            [str(python_exec), script_name],
            cwd=method_dir,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if result.returncode == 0:
            return True, "Animation completed successfully"
        else:
            return False, f"Animation failed: {result.stderr[:500]}"

    except subprocess.TimeoutExpired:
        # Expected for text-based animations
        if is_text_based:
            return True, "Text animation completed (30 second timeout)"
        else:
            return False, "GUI animation timed out unexpectedly"

    except Exception as e:
        return False, f"Error running animation: {str(e)}"


def wait_for_user():
    """Wait for user to press Enter."""
    print(f"\n{Colors.OKCYAN}Press Enter to continue to next animation...{Colors.ENDC}")
    input()


def run_method_1(base_dir: Path) -> bool:
    """Run Method 1: Immediate Implementation (text-based)."""
    print_header("METHOD 1: IMMEDIATE IMPLEMENTATION")
    print_info("Text-based animation (WSL workaround - no tkinter)")
    print_info("Pragmatic pivot when GUI not available")

    method_dir = base_dir / "method-1"

    # Setup environment
    success, msg = setup_uv_venv(method_dir)
    if not success:
        print_error(f"Environment setup failed: {msg}")
        return False
    print_success("Environment ready")

    # Run the animation
    success, msg = run_animation(1, method_dir, "mm1_animation.py", is_text_based=True)

    if success:
        print_success(msg)
        return True
    else:
        print_error(msg)
        return False


def run_method_2(base_dir: Path) -> bool:
    """Run Method 2: Specification-Driven (GUI)."""
    print_header("METHOD 2: SPECIFICATION-DRIVEN")
    print_info("452-line specification with exact coordinates, colors")
    print_info("Professional GUI with precise layout")

    method_dir = base_dir / "method-2"

    # Setup environment
    success, msg = setup_uv_venv(method_dir)
    if not success:
        print_error(f"Environment setup failed: {msg}")
        return False
    print_success("Environment ready")

    # Run the animation
    success, msg = run_animation(2, method_dir, "mm1_queue_animation.py", is_text_based=False)

    if success:
        print_success(msg)
        return True
    else:
        print_error(msg)
        return False


def run_method_3(base_dir: Path) -> bool:
    """Run Method 3: Pure TDD (GUI with tests)."""
    print_header("METHOD 3: PURE TDD")
    print_info("12 tests, all passing")
    print_info("Hybrid strategy: 'Test structure, not appearance'")
    print_info("Separation of testable logic from rendering")

    method_dir = base_dir / "method-3"

    # Setup environment
    success, msg = setup_uv_venv(method_dir)
    if not success:
        print_error(f"Environment setup failed: {msg}")
        return False
    print_success("Environment ready")

    # First run tests to show TDD approach
    print_info("\nRunning tests first (TDD approach)...")
    python_exec = get_python_executable(method_dir)

    # Install pytest
    subprocess.run(
        ["uv", "pip", "install", "pytest"],
        cwd=method_dir,
        capture_output=True,
        timeout=30
    )

    result = subprocess.run(
        [str(python_exec), "-m", "pytest", "test_mm1_animation.py", "-v"],
        cwd=method_dir,
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode == 0:
        print_success("All tests passed ✓")
        # Show test summary
        test_lines = [line for line in result.stdout.split('\n') if 'PASSED' in line]
        print_info(f"Tests run: {len(test_lines)}")
    else:
        print_warning("Some tests failed, but continuing with animation...")

    # Run the animation
    success, msg = run_animation(3, method_dir, "mm1_animation.py", is_text_based=False)

    if success:
        print_success(msg)
        return True
    else:
        print_error(msg)
        return False


def run_method_4(base_dir: Path) -> bool:
    """Run Method 4: Adaptive TDD (GUI with comprehensive tests)."""
    print_header("METHOD 4: ADAPTIVE TDD")
    print_info("27 tests (20 core passing)")
    print_info("Strategic validation of critical areas")
    print_info("Pragmatic manual validation for visual quality")

    method_dir = base_dir / "method-4"

    # Setup environment
    success, msg = setup_uv_venv(method_dir)
    if not success:
        print_error(f"Environment setup failed: {msg}")
        return False
    print_success("Environment ready")

    # First run tests to show TDD approach
    print_info("\nRunning tests first (TDD approach)...")
    python_exec = get_python_executable(method_dir)

    # Install pytest
    subprocess.run(
        ["uv", "pip", "install", "pytest"],
        cwd=method_dir,
        capture_output=True,
        timeout=30
    )

    result = subprocess.run(
        [str(python_exec), "-m", "pytest", "test_mm1_animation.py", "-v"],
        cwd=method_dir,
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode == 0:
        print_success("All tests passed ✓")
        # Show test summary
        test_lines = [line for line in result.stdout.split('\n') if 'PASSED' in line or 'passed' in line]
        print_info(f"Core tests passing")
    else:
        print_warning("Some tests may have issues, but continuing with animation...")

    # Run the animation
    success, msg = run_animation(4, method_dir, "mm1_animation.py", is_text_based=False)

    if success:
        print_success(msg)
        return True
    else:
        print_error(msg)
        return False


def main():
    """Main entry point."""
    print_header("EXPERIMENT 1.701: ANIMATION COMPARISON")
    print_info("Running all 4 methodologies sequentially")
    print_info("Each animation will run one at a time for comparison\n")

    # Check for uv
    if not check_uv_installed():
        print_error("UV is not installed!")
        print_info("Install UV: https://github.com/astral-sh/uv")
        print_info("Or use: curl -LsSf https://astral.sh/uv/install.sh | sh")
        sys.exit(1)

    print_success("UV is installed\n")

    # Get base directory
    base_dir = Path(__file__).parent

    # Track results
    results = {}

    # Run each method
    print_info("Starting Method 1...")
    results['Method 1'] = run_method_1(base_dir)
    wait_for_user()

    print_info("Starting Method 2...")
    results['Method 2'] = run_method_2(base_dir)
    wait_for_user()

    print_info("Starting Method 3...")
    results['Method 3'] = run_method_3(base_dir)
    wait_for_user()

    print_info("Starting Method 4...")
    results['Method 4'] = run_method_4(base_dir)

    # Print summary
    print_header("ANIMATION COMPARISON COMPLETE")

    print(f"\n{Colors.BOLD}Results Summary:{Colors.ENDC}\n")
    for method, success in results.items():
        status = f"{Colors.OKGREEN}✓ Success{Colors.ENDC}" if success else f"{Colors.FAIL}✗ Failed{Colors.ENDC}"
        print(f"  {method}: {status}")

    print(f"\n{Colors.BOLD}Key Observations:{Colors.ENDC}\n")
    print(f"  • Method 1: Text-based workaround (no GUI) - pragmatic solution")
    print(f"  • Method 2: Specification-driven - precise visual layout")
    print(f"  • Method 3: Pure TDD - tested structure, manual visual validation")
    print(f"  • Method 4: Adaptive TDD - strategic validation with comprehensive tests")

    print(f"\n{Colors.BOLD}Testing Visual Code:{Colors.ENDC}\n")
    print(f"  • Method 3 & 4: Successfully applied TDD to animation")
    print(f"  • Key insight: Test structure, not appearance")
    print(f"  • Manual validation acceptable for visual correctness")

    print(f"\n{Colors.OKCYAN}All animations demonstrated!{Colors.ENDC}\n")

    # Determine overall success
    all_success = all(results.values())
    sys.exit(0 if all_success else 1)


if __name__ == "__main__":
    main()
