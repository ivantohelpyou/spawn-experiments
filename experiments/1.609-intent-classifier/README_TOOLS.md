# Intent Classifier Tools

Two tools for working with the experiment results:

## 1. Comparison Tool (`compare_all.py`)

Compare all 8 implementations side-by-side.

### Usage

**Demo mode** (4 sample queries):
```bash
python compare_all.py --demo
```

**Interactive mode** (enter your own queries):
```bash
python compare_all.py --interactive
# or
python compare_all.py -i
```

**Single query**:
```bash
python compare_all.py --query "What's the weather?" --intents "weather,news,search"
```

### Example Output

```
================================================================================
QUERY: What's the weather like today?
INTENTS: weather, news, calendar, search, chat
================================================================================

LEVEL A (Baseline Prompts)
--------------------------------------------------------------------------------
  ✓ Method 1 (Immediate)
     Intent:     weather
     Confidence: 0.95 ████████████████████
     Entities:   {'time': 'today'}

  ✓ Method 2 (Spec-Driven)
     Intent:     weather
     Confidence: 0.95 ████████████████████
     ...

LEVEL B (Optimized Prompts)
--------------------------------------------------------------------------------
  ✓ Method 1 (Immediate)
     Intent:     weather
     Confidence: 0.95 ████████████████████
     ...

CONSENSUS: weather (8/8 implementations agree)
CONFIDENCE RANGE: 0.95 - 0.95
```

---

## 2. Production CLI (`intent_cli.py`)

Production-ready CLI using Level A Method 4 (Adaptive TDD) - the best implementation.

### Usage

**Interactive mode** (recommended for testing):
```bash
python intent_cli.py
# or
python intent_cli.py -i
```

**Single query**:
```bash
python intent_cli.py -q "What's the weather?" -I "weather,news,search"
```

**Verbose output**:
```bash
python intent_cli.py -q "Add milk to todo" -I "todo_add,todo_list" -v
```

**Batch processing**:
```bash
# Create input.json:
# [
#   {"query": "What's the weather?", "intents": ["weather", "news"]},
#   {"query": "Add milk", "intents": ["todo_add", "todo_list"]}
# ]

python intent_cli.py --batch input.json --output results.json
```

**With real Ollama** (requires ollama running):
```bash
python intent_cli.py -q "What's the weather?" -I "weather,news" --real-llm
```

### Interactive Mode Commands

- `quit`, `exit`, `q` - Exit
- `help`, `h` - Show help
- `history` - Show classification history
- `intents` - Show/change current intents

### Example Session

```bash
$ python intent_cli.py

============================================================
INTENT CLASSIFIER CLI - Interactive Mode
============================================================

Using: Level A Method 4 (Adaptive TDD)
Mode: Demo (mock LLM for fast testing)

Commands:
  quit, exit, q - Exit
  help, h       - Show help
  history       - Show classification history
  intents       - Show/change current intents

============================================================

Current intents: weather, todo_add, todo_list, calendar, search, chat

Query> What's the weather like today?

────────────────────────────────────────────────────────────
Query: What's the weather like today?
────────────────────────────────────────────────────────────
Intent:     weather
Confidence: 85.0% ████████████████████
────────────────────────────────────────────────────────────

Query> Add buy milk to my list

────────────────────────────────────────────────────────────
Query: Add buy milk to my list
────────────────────────────────────────────────────────────
Intent:     todo_add
Confidence: 85.0% ████████████████████
────────────────────────────────────────────────────────────

Query> history

Classification History (2 entries):

1. Query: What's the weather like today?
   Intent: weather (0.85)

2. Query: Add buy milk to my list
   Intent: todo_add (0.85)

Query> quit

Goodbye! 👋
```

---

## Why These Tools?

### Comparison Tool
- See how all implementations compare
- Validate that all methods work correctly
- Demonstrate methodology differences
- Research tool for analysis

### Production CLI
- **Uses best implementation** (Level A Method 4: fastest, good quality, maintainable)
- **Ready for integration** into chatbots, assistants, etc.
- **Batch processing** for testing/evaluation
- **Demo mode** works without Ollama running
- **Simple interface** for quick testing

---

## Integration Example

```python
# Import the production CLI
from intent_cli import IntentClassifierCLI

# Create instance
cli = IntentClassifierCLI()

# Classify a query
result = cli.classify(
    query="What's the weather?",
    intents=["weather", "news", "search"],
    use_real_llm=False  # True to use real Ollama
)

print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
```

---

## Requirements

**For demo mode** (default):
- Python 3.7+
- No external dependencies

**For real LLM mode**:
- Python 3.7+
- Ollama installed and running
- `ollama` Python package: `pip install ollama`

---

## Files

```
experiments/1.609-intent-classifier/
├── compare_all.py          # Compare all 8 implementations
├── intent_cli.py           # Production CLI tool
├── README_TOOLS.md         # This file
├── level-a-method-1/       # Implementation 1
├── level-a-method-2/       # Implementation 2
├── ...                     # Other implementations
└── test_dataset.json       # Test queries
```

---

## Next Steps

1. **Try the comparison tool**: `python compare_all.py --demo`
2. **Try the CLI**: `python intent_cli.py -i`
3. **Integrate into your app**: Use `intent_cli.py` as a module
4. **Test with real Ollama**: Add `--real-llm` flag

---

**Recommendation**: For production use, `intent_cli.py` is production-ready. It uses Level A Method 4, which achieved the best speed/quality balance (3m 52s development time, 85/100 quality score, 171 lines of code).
