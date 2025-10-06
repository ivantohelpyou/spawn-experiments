"""
Simple test runner for intent classifier tests (no pytest required).
"""
import sys
import traceback
from test_intent_classifier import (
    test_classify_intent_valid,
    test_classify_intent_empty_query,
    test_classify_intent_empty_intents,
    test_classify_intent_invalid_intent_from_llm,
    test_classify_intent_malformed_json,
    test_classify_intent_missing_fields,
    test_classify_intent_invalid_confidence,
    test_classify_intent_markdown_wrapped_json,
    test_classify_intent_optional_fields_missing,
    test_classify_intent_invalid_entities_type,
    test_llm_timeout_error,
    test_llm_unavailable_error,
    test_prompt_contains_optimization_features,
    test_parse_llm_response_valid,
    test_classify_intent_realistic_todo_add,
    test_classify_intent_ambiguous_query,
)


def run_test(test_func, test_name):
    """Run a single test function."""
    try:
        test_func()
        print(f"✓ {test_name}")
        return True
    except AssertionError as e:
        print(f"✗ {test_name}")
        print(f"  AssertionError: {e}")
        return False
    except Exception as e:
        print(f"✗ {test_name}")
        print(f"  Exception: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("Running Intent Classifier Tests (Method 4 - Adaptive TDD)")
    print("=" * 70)

    tests = [
        (test_classify_intent_valid, "test_classify_intent_valid"),
        (test_classify_intent_empty_query, "test_classify_intent_empty_query"),
        (test_classify_intent_empty_intents, "test_classify_intent_empty_intents"),
        (test_classify_intent_invalid_intent_from_llm, "test_classify_intent_invalid_intent_from_llm"),
        (test_classify_intent_malformed_json, "test_classify_intent_malformed_json"),
        (test_classify_intent_missing_fields, "test_classify_intent_missing_fields"),
        (test_classify_intent_invalid_confidence, "test_classify_intent_invalid_confidence"),
        (test_classify_intent_markdown_wrapped_json, "test_classify_intent_markdown_wrapped_json"),
        (test_classify_intent_optional_fields_missing, "test_classify_intent_optional_fields_missing"),
        (test_classify_intent_invalid_entities_type, "test_classify_intent_invalid_entities_type"),
        (test_llm_timeout_error, "test_llm_timeout_error"),
        (test_llm_unavailable_error, "test_llm_unavailable_error"),
        (test_prompt_contains_optimization_features, "test_prompt_contains_optimization_features"),
        (test_parse_llm_response_valid, "test_parse_llm_response_valid"),
        (test_classify_intent_realistic_todo_add, "test_classify_intent_realistic_todo_add"),
        (test_classify_intent_ambiguous_query, "test_classify_intent_ambiguous_query"),
    ]

    passed = 0
    failed = 0

    for test_func, test_name in tests:
        if run_test(test_func, test_name):
            passed += 1
        else:
            failed += 1

    print("=" * 70)
    print(f"Results: {passed} passed, {failed} failed out of {len(tests)} tests")

    if failed > 0:
        sys.exit(1)
    else:
        print("\nAll tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
