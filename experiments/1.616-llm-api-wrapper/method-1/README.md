# LLM API Wrapper - Method 1 (Immediate Implementation)

Simple, straightforward LLM API wrapper with unified interface for multiple providers.

## Implementation Approach

**Method 1: Immediate Implementation**
- Build quickly, prioritize getting it working
- Simple if/else branching (no base class abstraction)
- Basic error handling
- Focus on happy path
- Minimal testing (mocked + few integration tests)

## Features

- Unified interface for Claude and Ollama
- Automatic API key loading from config file
- Response normalization to standard format
- Basic error handling (timeout, auth, network, API errors)
- Simple, readable code (~300 LOC total)

## Supported Providers

1. **Claude (Anthropic)** - Cloud API (requires API key)
2. **Ollama** - Local API (no key required)

## Installation

```bash
pip install anthropic requests pytest pytest-mock
```

## Usage

### Basic Usage

```python
from llm_wrapper import LLMWrapper

# Create wrapper for Claude
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514"
)

# Generate response
result = wrapper.generate(
    prompt="What is 2+2?",
    max_tokens=100,
    temperature=0.7
)

print(result["text"])  # "4"
print(result["tokens"])  # {"input": 10, "output": 3}
```

### Provider Switching

```python
# Switch to Ollama (same interface!)
wrapper = LLMWrapper(
    provider="ollama",
    model="llama3.2"
)

result = wrapper.generate("What is 2+2?")
print(result["text"])
```

### API Key Management

API keys are automatically loaded from `/home/ivanadamin/spawn-experiments/api-keys.json`:

```json
{
  "anthropic": {
    "api_key": "sk-ant-..."
  }
}
```

Or provide explicitly:

```python
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514",
    api_key="sk-ant-..."
)
```

### Response Format

All providers return a normalized response:

```python
{
    "text": "Generated text here",
    "provider": "claude",
    "model": "claude-sonnet-4-20250514",
    "tokens": {"input": 10, "output": 5},  # None for Ollama
    "metadata": {...}  # Provider-specific data
}
```

### Error Handling

```python
from llm_wrapper import (
    LLMWrapper,
    AuthenticationError,
    APIError
)

try:
    wrapper = LLMWrapper("claude", "model", api_key="invalid")
    result = wrapper.generate("test")
except AuthenticationError:
    print("Invalid API key")
except TimeoutError:
    print("Request timed out")
except ConnectionError:
    print("Network error")
except APIError:
    print("API error")
```

## Running Tests

```bash
# Run all mocked tests (no API calls, fast)
pytest test_llm_wrapper.py -v

# Run with integration tests (makes real API calls, costs ~$0.01)
pytest test_llm_wrapper.py -v -m integration

# Run all tests
pytest test_llm_wrapper.py -v
```

## Running Demo

```bash
python demo.py
```

## File Structure

```
method-1/
├── llm_wrapper.py       # Main implementation (~300 LOC)
├── test_llm_wrapper.py  # Tests (~380 LOC, mostly mocked)
├── demo.py              # Demo script
└── README.md            # This file
```

## Design Decisions

1. **Simple if/else branching** - No base class abstraction, straightforward logic
2. **Inline error handling** - Handle errors where they occur
3. **Minimal dependencies** - Only `requests` and standard library
4. **Mocked tests** - Avoid API costs during development
5. **Config file loading** - Automatic API key management

## Limitations

- Only 2 providers (Claude, Ollama)
- No streaming support
- No retry logic or rate limiting
- Basic error handling only
- No caching

## Cost Control

- All unit tests are mocked (no API calls)
- Only 1-2 integration tests use real APIs
- Integration tests use tiny prompts (5-10 tokens)
- Total test cost: ~$0.01

## Time Spent

Target: 15-20 minutes
Actual: [To be filled in after completion]
