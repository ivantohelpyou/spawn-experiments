#!/usr/bin/env python3
"""
Accuracy Evaluation Script

Measures classification accuracy of Level A and Level B implementations
against ground truth test dataset.
"""

import sys
import json
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

# Add implementation paths
sys.path.insert(0, str(Path(__file__).parent / "level-a-method-4"))


def load_test_dataset(path: str) -> dict:
    """Load ground truth test dataset."""
    with open(path, 'r') as f:
        return json.load(f)


def evaluate_implementation(implementation_path: str, test_cases: List[dict], intents: List[str]) -> Dict:
    """Evaluate a single implementation against test dataset."""
    # Load implementation
    sys.path.insert(0, implementation_path)
    try:
        import intent_classifier
        import importlib
        importlib.reload(intent_classifier)
    except Exception as e:
        return {"error": f"Failed to load implementation: {e}"}

    results = {
        "total": len(test_cases),
        "correct": 0,
        "incorrect": 0,
        "errors": 0,
        "by_category": defaultdict(lambda: {"correct": 0, "total": 0}),
        "by_intent": defaultdict(lambda: {"correct": 0, "total": 0, "confused_with": defaultdict(int)}),
        "failures": []
    }

    for test_case in test_cases:
        query = test_case["query"]
        expected = test_case["expected_intent"]
        category = test_case["category"]

        try:
            # Classify
            result = intent_classifier.classify_intent(query, intents)
            predicted = result.intent

            # Track results
            results["by_category"][category]["total"] += 1
            results["by_intent"][expected]["total"] += 1

            if predicted == expected:
                results["correct"] += 1
                results["by_category"][category]["correct"] += 1
                results["by_intent"][expected]["correct"] += 1
            else:
                results["incorrect"] += 1
                results["by_intent"][expected]["confused_with"][predicted] += 1
                results["failures"].append({
                    "id": test_case["id"],
                    "query": query,
                    "expected": expected,
                    "predicted": predicted,
                    "confidence": result.confidence,
                    "category": category
                })

        except Exception as e:
            results["errors"] += 1
            results["failures"].append({
                "id": test_case["id"],
                "query": query,
                "expected": expected,
                "error": str(e),
                "category": category
            })

    # Calculate accuracies
    results["accuracy"] = results["correct"] / results["total"] if results["total"] > 0 else 0

    for category in results["by_category"]:
        cat_data = results["by_category"][category]
        cat_data["accuracy"] = cat_data["correct"] / cat_data["total"] if cat_data["total"] > 0 else 0

    for intent in results["by_intent"]:
        intent_data = results["by_intent"][intent]
        intent_data["accuracy"] = intent_data["correct"] / intent_data["total"] if intent_data["total"] > 0 else 0

    return results


def print_results(name: str, results: Dict):
    """Print evaluation results in readable format."""
    print("\n" + "="*80)
    print(f"{name}")
    print("="*80)

    if "error" in results:
        print(f"❌ Error: {results['error']}")
        return

    # Overall accuracy
    accuracy_pct = results["accuracy"] * 100
    print(f"\n📊 Overall Accuracy: {results['correct']}/{results['total']} ({accuracy_pct:.1f}%)")

    if results["errors"] > 0:
        print(f"⚠️  Errors: {results['errors']}")

    # By category
    print("\n📋 Accuracy by Category:")
    for category in sorted(results["by_category"].keys()):
        cat_data = results["by_category"][category]
        acc = cat_data["accuracy"] * 100
        print(f"  {category:12s}: {cat_data['correct']:2d}/{cat_data['total']:2d} ({acc:5.1f}%)")

    # By intent
    print("\n🎯 Accuracy by Intent:")
    for intent in sorted(results["by_intent"].keys()):
        intent_data = results["by_intent"][intent]
        acc = intent_data["accuracy"] * 100
        print(f"  {intent:12s}: {intent_data['correct']:2d}/{intent_data['total']:2d} ({acc:5.1f}%)")

        # Show confusion
        if intent_data["confused_with"]:
            confused = ", ".join([f"{k}({v})" for k, v in intent_data["confused_with"].items()])
            print(f"               Confused with: {confused}")

    # Top failures
    if results["failures"]:
        print(f"\n❌ Top Failures ({min(10, len(results['failures']))} of {len(results['failures'])}):")
        for failure in results["failures"][:10]:
            if "error" in failure:
                print(f"\n  #{failure['id']} [{failure['category']}]")
                print(f"    Query: {failure['query']}")
                print(f"    Error: {failure['error']}")
            else:
                print(f"\n  #{failure['id']} [{failure['category']}]")
                print(f"    Query: {failure['query']}")
                print(f"    Expected: {failure['expected']} | Got: {failure['predicted']} (conf: {failure['confidence']:.2f})")


def compare_implementations(level_a_results: Dict, level_b_results: Dict):
    """Compare Level A vs Level B performance."""
    print("\n" + "="*80)
    print("COMPARISON: Level A vs Level B")
    print("="*80)

    print(f"\nOverall Accuracy:")
    print(f"  Level A: {level_a_results['accuracy']*100:.1f}%")
    print(f"  Level B: {level_b_results['accuracy']*100:.1f}%")

    diff = (level_b_results['accuracy'] - level_a_results['accuracy']) * 100
    if diff > 0:
        print(f"  Δ: +{diff:.1f}% (Level B better)")
    elif diff < 0:
        print(f"  Δ: {diff:.1f}% (Level A better)")
    else:
        print(f"  Δ: 0.0% (Tie)")

    print(f"\nBy Category:")
    for category in ["clear", "ambiguous", "edge"]:
        a_acc = level_a_results["by_category"][category]["accuracy"] * 100
        b_acc = level_b_results["by_category"][category]["accuracy"] * 100
        diff = b_acc - a_acc
        symbol = "✓" if diff >= 0 else "✗"
        print(f"  {category:12s}: A={a_acc:5.1f}% B={b_acc:5.1f}% Δ={diff:+5.1f}% {symbol}")


def main():
    # Load test dataset
    test_data = load_test_dataset("test_dataset_ground_truth.json")
    test_cases = test_data["test_cases"]
    intents = test_data["metadata"]["intents"]

    print(f"Loaded {len(test_cases)} test cases")
    print(f"Intents: {', '.join(intents)}")

    # Evaluate Level A Method 4
    print("\n🔍 Evaluating Level A (Baseline)...")
    level_a_results = evaluate_implementation(
        "level-a-method-4",
        test_cases,
        intents
    )

    # Evaluate Level B Method 4
    print("🔍 Evaluating Level B (Optimized)...")
    level_b_results = evaluate_implementation(
        "level-b-method-4",
        test_cases,
        intents
    )

    # Print results
    print_results("LEVEL A (Baseline Prompts) - Method 4", level_a_results)
    print_results("LEVEL B (Optimized Prompts) - Method 4", level_b_results)

    # Compare
    if "error" not in level_a_results and "error" not in level_b_results:
        compare_implementations(level_a_results, level_b_results)

    # Save results
    with open("accuracy_results.json", "w") as f:
        json.dump({
            "level_a": level_a_results,
            "level_b": level_b_results,
            "test_dataset": "test_dataset_ground_truth.json",
            "timestamp": "2025-10-06"
        }, f, indent=2, default=str)

    print("\n✅ Results saved to accuracy_results.json")


if __name__ == "__main__":
    main()
