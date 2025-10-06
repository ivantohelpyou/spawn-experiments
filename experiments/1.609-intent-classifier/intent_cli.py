#!/usr/bin/env python3
"""
Intent Classifier CLI Tool

A production-ready CLI using the best implementation (Level A Method 4).
"""

import sys
import json
import argparse
from pathlib import Path
from typing import List, Optional

# Add Level A Method 4 to path
sys.path.insert(0, str(Path(__file__).parent / "level-a-method-4"))

try:
    from intent_classifier import classify_intent, IntentResult
except ImportError:
    print("❌ Error: Could not import intent_classifier from level-a-method-4")
    print("Make sure the implementation exists in level-a-method-4/intent_classifier.py")
    sys.exit(1)


class IntentClassifierCLI:
    """Command-line interface for intent classification."""

    def __init__(self):
        self.history = []

    def classify(
        self,
        query: str,
        intents: List[str],
        verbose: bool = False,
        use_real_llm: bool = False
    ) -> IntentResult:
        """Classify a query."""
        if use_real_llm:
            # Use real Ollama (requires ollama running)
            result = classify_intent(query, intents)
        else:
            # Use mock for demo
            from unittest.mock import Mock
            mock_llm = Mock()

            # Simple mock logic
            intent = self._guess_intent(query, intents)
            confidence = 0.85

            mock_llm.generate = Mock(return_value={
                "response": intent
            })

            result = classify_intent(query, intents, llm_client=mock_llm)

        # Save to history
        self.history.append({
            "query": query,
            "intents": intents,
            "result": {
                "intent": result.intent,
                "confidence": result.confidence
            }
        })

        return result

    def _guess_intent(self, query: str, intents: List[str]) -> str:
        """Simple heuristic to guess intent for demo mode."""
        query_lower = query.lower()

        # Weather keywords
        if any(word in query_lower for word in ["weather", "rain", "sunny", "temperature", "forecast"]):
            for intent in intents:
                if "weather" in intent.lower():
                    return intent

        # Todo keywords
        if any(word in query_lower for word in ["add", "create", "new task", "todo"]):
            for intent in intents:
                if "add" in intent.lower() or "create" in intent.lower():
                    return intent

        # List keywords
        if any(word in query_lower for word in ["show", "list", "display", "view"]):
            for intent in intents:
                if "list" in intent.lower() or "view" in intent.lower():
                    return intent

        # Calendar keywords
        if any(word in query_lower for word in ["meeting", "calendar", "appointment", "schedule"]):
            for intent in intents:
                if "calendar" in intent.lower() or "meeting" in intent.lower():
                    return intent

        # Search keywords
        if any(word in query_lower for word in ["search", "find", "look for", "?"]):
            for intent in intents:
                if "search" in intent.lower():
                    return intent

        # Default to first intent
        return intents[0] if intents else "unknown"

    def print_result(self, query: str, intents: List[str], result: IntentResult, verbose: bool = False):
        """Print classification result."""
        confidence_bar = "█" * int(result.confidence * 20)
        confidence_pct = result.confidence * 100

        print("\n" + "─"*60)
        print(f"Query: {query}")
        print("─"*60)
        print(f"Intent:     {result.intent}")
        print(f"Confidence: {confidence_pct:.1f}% {confidence_bar}")

        if verbose:
            print(f"\nAvailable intents: {', '.join(intents)}")
            if hasattr(result, 'entities') and result.entities:
                print(f"Entities: {json.dumps(result.entities, indent=2)}")
            if hasattr(result, 'reasoning') and result.reasoning:
                print(f"Reasoning: {result.reasoning}")

        print("─"*60 + "\n")

    def interactive_mode(self, intents: Optional[List[str]] = None, use_real_llm: bool = True):
        """Run in interactive mode."""
        print("\n" + "="*60)
        print("INTENT CLASSIFIER CLI - Interactive Mode")
        print("="*60)
        print("\nUsing: Level A Method 4 (Adaptive TDD)")
        print(f"Mode: {'Real Ollama LLM' if use_real_llm else 'Demo (mock LLM)'}")

        if use_real_llm:
            print("\n⚠️  Note: Requires Ollama running with llama3.2 model")
            print("   Start Ollama: ollama serve")
            print("   Pull model: ollama pull llama3.2")

        print("\nCommands:")
        print("  quit, exit, q - Exit")
        print("  help, h       - Show help")
        print("  history       - Show classification history")
        print("  intents       - Show/change current intents")
        print("\n" + "="*60 + "\n")

        # Default intents
        if intents is None:
            intents = ["weather", "todo_add", "todo_list", "calendar", "search", "chat"]

        print(f"Current intents: {', '.join(intents)}\n")

        while True:
            try:
                query = input("Query> ").strip()

                if not query:
                    continue

                # Handle commands
                if query.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye! 👋")
                    break

                if query.lower() in ['help', 'h']:
                    print("\nEnter a natural language query to classify.")
                    print("The system will classify it into one of the available intents.")
                    print(f"\nCurrent intents: {', '.join(intents)}")
                    continue

                if query.lower() == 'history':
                    if not self.history:
                        print("\nNo classification history yet.")
                    else:
                        print(f"\nClassification History ({len(self.history)} entries):")
                        for i, entry in enumerate(self.history[-10:], 1):
                            print(f"\n{i}. Query: {entry['query']}")
                            print(f"   Intent: {entry['result']['intent']} ({entry['result']['confidence']:.2f})")
                    continue

                if query.lower() == 'intents':
                    print(f"\nCurrent intents: {', '.join(intents)}")
                    change = input("Enter new comma-separated intents (or press Enter to keep): ").strip()
                    if change:
                        intents = [i.strip() for i in change.split(",")]
                        print(f"Updated intents: {', '.join(intents)}")
                    continue

                # Classify
                result = self.classify(query, intents, verbose=False, use_real_llm=use_real_llm)
                self.print_result(query, intents, result, verbose=False)

            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

    def batch_mode(self, input_file: str, output_file: Optional[str] = None):
        """Process queries from a file."""
        try:
            with open(input_file, 'r') as f:
                data = json.load(f)

            results = []

            for item in data:
                query = item.get('query')
                intents = item.get('intents', [])

                if not query or not intents:
                    print(f"⚠️  Skipping invalid entry: {item}")
                    continue

                result = self.classify(query, intents, use_real_llm=False)

                results.append({
                    "query": query,
                    "intents": intents,
                    "classified_intent": result.intent,
                    "confidence": result.confidence
                })

                print(f"✓ {query} → {result.intent} ({result.confidence:.2f})")

            # Save results
            if output_file:
                with open(output_file, 'w') as f:
                    json.dump(results, f, indent=2)
                print(f"\n✅ Results saved to {output_file}")

            return results

        except Exception as e:
            print(f"❌ Error processing file: {e}")
            return []


def main():
    parser = argparse.ArgumentParser(
        description="Intent Classifier CLI - Production-ready tool using Level A Method 4",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python intent_cli.py -i

  # Single query
  python intent_cli.py -q "What's the weather?" -I weather,news,search

  # Batch processing
  python intent_cli.py --batch input.json --output results.json

  # Verbose output
  python intent_cli.py -q "Add milk to todo" -I todo_add,todo_list -v
        """
    )

    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="Interactive mode"
    )

    parser.add_argument(
        "-q", "--query",
        help="Single query to classify"
    )

    parser.add_argument(
        "-I", "--intents",
        help="Comma-separated list of intents"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )

    parser.add_argument(
        "--batch",
        help="Batch mode: process queries from JSON file"
    )

    parser.add_argument(
        "--output",
        help="Output file for batch mode results"
    )

    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use mock LLM (demo mode, no Ollama required)"
    )

    args = parser.parse_args()

    cli = IntentClassifierCLI()

    # Use real LLM by default, mock only if --mock flag is set
    use_real_llm = not args.mock

    if args.batch:
        cli.batch_mode(args.batch, args.output)
    elif args.interactive:
        intents = None
        if args.intents:
            intents = [i.strip() for i in args.intents.split(",")]
        cli.interactive_mode(intents, use_real_llm=use_real_llm)
    elif args.query:
        if not args.intents:
            print("❌ Error: --intents required when using --query")
            sys.exit(1)

        intents = [i.strip() for i in args.intents.split(",")]
        result = cli.classify(args.query, intents, args.verbose, use_real_llm)
        cli.print_result(args.query, intents, result, args.verbose)
    else:
        # Default to interactive mode with real LLM
        cli.interactive_mode(use_real_llm=use_real_llm)


if __name__ == "__main__":
    main()
