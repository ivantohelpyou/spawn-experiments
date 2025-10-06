#!/usr/bin/env python3
"""
Intent Classifier Comparison Tool

Runs the same test queries through all 8 implementations and compares results.
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass
from unittest.mock import Mock

# Add all implementation directories to path
BASE_DIR = Path(__file__).parent
for method_dir in BASE_DIR.glob("level-*/"):
    sys.path.insert(0, str(method_dir))


@dataclass
class ComparisonResult:
    """Result from one implementation."""
    implementation: str
    intent: str
    confidence: float
    entities: Dict[str, Any]
    reasoning: str
    error: str = ""


def create_mock_llm(intent: str, confidence: float = 0.95) -> Mock:
    """Create a mock LLM client that returns predictable results."""
    mock = Mock()

    # For Level A (simple response)
    mock.generate = Mock(return_value={
        "response": json.dumps({
            "intent": intent,
            "confidence": confidence,
            "entities": {"time": "today"} if "weather" in intent else {},
            "reasoning": f"Classified as {intent}"
        })
    })

    return mock


def load_implementation(level: str, method: str):
    """Load an implementation module."""
    module_path = BASE_DIR / f"level-{level}-method-{method}"

    # Reset sys.path and add this specific module
    old_path = sys.path.copy()
    sys.path = [str(module_path)] + sys.path

    try:
        # Import the module
        import intent_classifier
        # Force reload to get fresh copy
        import importlib
        importlib.reload(intent_classifier)
        return intent_classifier
    except Exception as e:
        return None
    finally:
        sys.path = old_path


def run_comparison(query: str, intents: List[str], use_mock: bool = True) -> List[ComparisonResult]:
    """Run the same query through all 8 implementations."""
    results = []

    implementations = [
        ("a", "1", "Level A - Method 1 (Immediate)"),
        ("a", "2", "Level A - Method 2 (Spec-Driven)"),
        ("a", "3", "Level A - Method 3 (TDD)"),
        ("a", "4", "Level A - Method 4 (Adaptive)"),
        ("b", "1", "Level B - Method 1 (Immediate)"),
        ("b", "2", "Level B - Method 2 (Spec-Driven)"),
        ("b", "3", "Level B - Method 3 (TDD)"),
        ("b", "4", "Level B - Method 4 (Adaptive)"),
    ]

    for level, method, name in implementations:
        try:
            module = load_implementation(level, method)
            if module is None:
                results.append(ComparisonResult(
                    implementation=name,
                    intent="",
                    confidence=0.0,
                    entities={},
                    reasoning="",
                    error="Failed to load module"
                ))
                continue

            # Create mock LLM
            if use_mock:
                # Determine expected intent based on query
                expected_intent = "weather" if "weather" in query.lower() else \
                                "todo_add" if "add" in query.lower() else \
                                "calendar" if "meeting" in query.lower() else \
                                "search" if "search" in query.lower() or "?" in query else \
                                intents[0]

                mock_llm = create_mock_llm(expected_intent)
                result = module.classify_intent(query, intents, llm_client=mock_llm)
            else:
                result = module.classify_intent(query, intents)

            results.append(ComparisonResult(
                implementation=name,
                intent=result.intent,
                confidence=result.confidence,
                entities=result.entities if hasattr(result, 'entities') else {},
                reasoning=result.reasoning if hasattr(result, 'reasoning') else ""
            ))

        except Exception as e:
            results.append(ComparisonResult(
                implementation=name,
                intent="",
                confidence=0.0,
                entities={},
                reasoning="",
                error=str(e)
            ))

    return results


def print_comparison(query: str, intents: List[str], results: List[ComparisonResult]):
    """Print comparison results in a nice table format."""
    print("\n" + "="*80)
    print(f"QUERY: {query}")
    print(f"INTENTS: {', '.join(intents)}")
    print("="*80)

    # Group by level
    level_a_results = [r for r in results if "Level A" in r.implementation]
    level_b_results = [r for r in results if "Level B" in r.implementation]

    def print_level_results(level_name: str, level_results: List[ComparisonResult]):
        print(f"\n{level_name}")
        print("-"*80)

        for result in level_results:
            method_name = result.implementation.split(" - ")[1]

            if result.error:
                print(f"  ❌ {method_name}")
                print(f"     Error: {result.error}")
            else:
                confidence_bar = "█" * int(result.confidence * 20)
                print(f"  ✓ {method_name}")
                print(f"     Intent:     {result.intent}")
                print(f"     Confidence: {result.confidence:.2f} {confidence_bar}")
                if result.entities:
                    print(f"     Entities:   {result.entities}")
                if result.reasoning:
                    reasoning_short = result.reasoning[:60] + "..." if len(result.reasoning) > 60 else result.reasoning
                    print(f"     Reasoning:  {reasoning_short}")
            print()

    print_level_results("LEVEL A (Baseline Prompts)", level_a_results)
    print_level_results("LEVEL B (Optimized Prompts)", level_b_results)

    # Show consensus
    intents_found = [r.intent for r in results if not r.error]
    if intents_found:
        from collections import Counter
        consensus = Counter(intents_found).most_common(1)[0]
        print(f"\nCONSENSUS: {consensus[0]} ({consensus[1]}/8 implementations agree)")

    # Show confidence range
    confidences = [r.confidence for r in results if not r.error]
    if confidences:
        print(f"CONFIDENCE RANGE: {min(confidences):.2f} - {max(confidences):.2f}")


def run_demo():
    """Run a demo with sample queries."""
    test_cases = [
        {
            "query": "What's the weather like today?",
            "intents": ["weather", "news", "calendar", "search", "chat"]
        },
        {
            "query": "Add buy milk to my todo list",
            "intents": ["todo_add", "todo_list", "todo_complete", "reminder", "calendar"]
        },
        {
            "query": "Do I have any meetings today?",
            "intents": ["calendar", "todo_list", "weather", "search"]
        },
        {
            "query": "Search for best pizza near me",
            "intents": ["search", "weather", "calendar", "todo_add"]
        },
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'#'*80}")
        print(f"# TEST CASE {i}/{len(test_cases)}")
        print(f"{'#'*80}")

        results = run_comparison(test_case["query"], test_case["intents"], use_mock=True)
        print_comparison(test_case["query"], test_case["intents"], results)

        if i < len(test_cases):
            input("\nPress Enter to continue to next test case...")


def interactive_mode():
    """Interactive CLI mode."""
    print("\n" + "="*80)
    print("INTENT CLASSIFIER COMPARISON TOOL")
    print("="*80)
    print("\nCompare all 8 implementations side-by-side with your own queries.")
    print("Type 'quit' or 'exit' to exit.\n")

    while True:
        try:
            # Get query
            query = input("\nEnter query (or 'quit'): ").strip()
            if query.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break

            if not query:
                print("Please enter a query.")
                continue

            # Get intents
            intents_input = input("Enter comma-separated intents: ").strip()
            if not intents_input:
                print("Please enter at least one intent.")
                continue

            intents = [i.strip() for i in intents_input.split(",")]

            # Run comparison
            results = run_comparison(query, intents, use_mock=True)
            print_comparison(query, intents, results)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Compare all 8 intent classifier implementations"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run demo with sample queries"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Interactive mode - enter your own queries"
    )
    parser.add_argument(
        "--query", "-q",
        help="Single query to classify"
    )
    parser.add_argument(
        "--intents",
        help="Comma-separated list of intents"
    )

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
    elif args.demo:
        run_demo()
    elif args.query and args.intents:
        intents = [i.strip() for i in args.intents.split(",")]
        results = run_comparison(args.query, intents, use_mock=True)
        print_comparison(args.query, intents, results)
    else:
        # Default to demo
        print("Running demo mode (use --help for options)")
        run_demo()
