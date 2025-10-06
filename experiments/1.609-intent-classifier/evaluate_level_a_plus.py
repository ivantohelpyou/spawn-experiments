#!/usr/bin/env python3
"""
Evaluate Level A+ accuracy against ground truth test dataset.
"""

import sys
import json
from pathlib import Path
from collections import defaultdict

# Add Level A+ implementation path
sys.path.insert(0, str(Path(__file__).parent / "level-a-plus"))

import intent_classifier


def load_test_dataset(path: str) -> dict:
    """Load ground truth test dataset."""
    with open(path, 'r') as f:
        return json.load(f)


def evaluate_level_a_plus(test_cases, intents):
    """Evaluate Level A+ against test dataset."""
    results = {
        "total": len(test_cases),
        "correct": 0,
        "incorrect": 0,
        "errors": 0,
        "by_category": defaultdict(lambda: {"correct": 0, "total": 0}),
        "by_intent": defaultdict(lambda: {"correct": 0, "total": 0, "confused_with": defaultdict(int)}),
        "failures": []
    }

    for i, test_case in enumerate(test_cases, 1):
        query = test_case["query"]
        expected = test_case["expected_intent"]
        category = test_case["category"]

        print(f"[{i}/{len(test_cases)}] Testing: {query[:50]}...")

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
                print(f"  ✓ Correct: {predicted} (conf: {result.confidence:.2f})")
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
                print(f"  ✗ Wrong: expected {expected}, got {predicted} (conf: {result.confidence:.2f})")

        except Exception as e:
            results["errors"] += 1
            results["failures"].append({
                "id": test_case["id"],
                "query": query,
                "expected": expected,
                "error": str(e),
                "category": category
            })
            print(f"  ✗ Error: {str(e)}")

    # Calculate accuracies
    results["accuracy"] = results["correct"] / results["total"] if results["total"] > 0 else 0

    for category in results["by_category"]:
        cat_data = results["by_category"][category]
        cat_data["accuracy"] = cat_data["correct"] / cat_data["total"] if cat_data["total"] > 0 else 0

    for intent in results["by_intent"]:
        intent_data = results["by_intent"][intent]
        intent_data["accuracy"] = intent_data["correct"] / intent_data["total"] if intent_data["total"] > 0 else 0

    return results


def print_results(results):
    """Print evaluation results."""
    print("\n" + "="*80)
    print("LEVEL A+ (Enhanced Baseline) - Evaluation Results")
    print("="*80)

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

    # Failures
    if results["failures"]:
        print(f"\n❌ Failures ({len(results['failures'])} total):")
        for failure in results["failures"]:
            if "error" in failure:
                print(f"\n  #{failure['id']} [{failure['category']}]")
                print(f"    Query: {failure['query']}")
                print(f"    Error: {failure['error']}")
            else:
                print(f"\n  #{failure['id']} [{failure['category']}]")
                print(f"    Query: {failure['query']}")
                print(f"    Expected: {failure['expected']} | Got: {failure['predicted']} (conf: {failure['confidence']:.2f})")


def compare_with_baselines(a_plus_results, level_a_acc=76.7, level_b_acc=85.0):
    """Compare Level A+ with Level A and Level B."""
    print("\n" + "="*80)
    print("COMPARISON: Level A vs Level A+ vs Level B")
    print("="*80)

    a_plus_acc = a_plus_results['accuracy'] * 100

    print(f"\nOverall Accuracy:")
    print(f"  Level A : {level_a_acc:.1f}%")
    print(f"  Level A+: {a_plus_acc:.1f}%")
    print(f"  Level B : {level_b_acc:.1f}%")

    delta_a = a_plus_acc - level_a_acc
    delta_b = a_plus_acc - level_b_acc

    print(f"\n  Δ (A+ vs A): {delta_a:+.1f}%")
    print(f"  Δ (A+ vs B): {delta_b:+.1f}%")

    if delta_a >= 8 and delta_b >= -2:
        print(f"\n  ✅ SUCCESS: Level A+ achieves target (85-90% range)")
    elif delta_a >= 5:
        print(f"\n  ⚠️  PARTIAL: Level A+ improves over A but below target")
    else:
        print(f"\n  ❌ MISS: Level A+ doesn't significantly improve over A")


def main():
    # Load test dataset
    print("Loading test dataset...")
    test_data = load_test_dataset("test_dataset_ground_truth.json")
    test_cases = test_data["test_cases"]
    intents = test_data["metadata"]["intents"]

    print(f"Loaded {len(test_cases)} test cases")
    print(f"Intents: {', '.join(intents)}")
    print("\n🔍 Evaluating Level A+...\n")

    # Evaluate
    results = evaluate_level_a_plus(test_cases, intents)

    # Print results
    print_results(results)

    # Compare with baselines
    compare_with_baselines(results)

    # Save results
    with open("level_a_plus_results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)

    print("\n✅ Results saved to level_a_plus_results.json")


if __name__ == "__main__":
    main()
