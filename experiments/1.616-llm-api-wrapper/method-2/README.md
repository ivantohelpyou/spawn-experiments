# LLM API Wrapper - Method 2 (Specification-Driven)

**Experiment**: 1.616 - LLM API Wrapper
**Method**: Method 2 (Specification-Driven Development)
**Date**: 2025-10-28

A unified Python wrapper for multiple LLM providers with comprehensive error handling, response normalization, and clean architecture.

---

## Features

- **Unified Interface**: Single API for multiple providers
- **Provider Support**: Claude (Anthropic) + Ollama (local)
- **Error Handling**: Custom exception hierarchy for all error scenarios
- **Response Normalization**: Consistent output format across providers
- **Config Management**: Automatic API key loading from config file
- **Extensible Design**: Easy to add new providers

---

## Installation

```bash
# Install dependencies
pip install anthropic requests pytest pytest-mock

# Optional: Install Ollama for local LLM
# Visit: https://ollama.ai
```

---

## Quick Start

```python
from llm_wrapper import LLMWrapper

# Create wrapper (loads API key from config)
wrapper = LLMWrapper(provider="claude", model="claude-sonnet-4-20250514")

# Generate text
response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)

print(response["text"])  # "2+2 equals 4."
print(response["provider"])  # "claude"
print(response["tokens"])  # {"input": 10, "output": 5}
```

---

## Usage Examples

### 1. Claude with Explicit API Key

```python
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514",
    api_key="sk-ant-..."
)

response = wrapper.generate(
    prompt="Explain quantum computing",
    max_tokens=200,
    temperature=0.7
)

print(response["text"])
```

### 2. Claude with Config File

```python
# API key loaded from api-keys.json automatically
wrapper = LLMWrapper(
    provider="claude",
    model="claude-sonnet-4-20250514"
)

response = wrapper.generate("Hello!")
```

### 3. Ollama (Local)

```python
wrapper = LLMWrapper(
    provider="ollama",
    model="llama3.2"
)

response = wrapper.generate(
    prompt="Write a haiku",
    max_tokens=50
)

print(response["text"])
```

### 4. Provider Switching

```python
# Create multiple wrappers
claude = LLMWrapper("claude", "claude-sonnet-4-20250514")
ollama = LLMWrapper("ollama", "llama3.2")

# Use whichever you need
response1 = claude.generate("Task 1")
response2 = ollama.generate("Task 2")
```

### 5. Error Handling

```python
from llm_wrapper import (
    LLMWrapper,
    AuthenticationError,
    TimeoutError,
    NetworkError,
    APIError
)

try:
    wrapper = LLMWrapper("claude", "claude-sonnet-4-20250514")
    response = wrapper.generate("Hello", timeout=5)
except AuthenticationError:
    print("Invalid API key")
except TimeoutError:
    print("Request timed out")
except NetworkError:
    print("Connection failed")
except APIError as e:
    print(f"API error: {e}")
```

---

## API Reference

### LLMWrapper

Main interface for all LLM providers.

```python
LLMWrapper(
    provider: str,              # "claude" or "ollama"
    model: str,                 # Model name
    api_key: Optional[str],     # API key (optional, loads from config)
    timeout: int = 30,          # Request timeout in seconds
    config_path: Optional[str]  # Path to api-keys.json
)
```

**Methods**:

- `generate(prompt, max_tokens=1000, temperature=0.7, **kwargs)` → Dict

### Response Format

All providers return a normalized response:

```python
{
    "text": str,              # Generated text
    "provider": str,          # Provider name ("claude", "ollama")
    "model": str,             # Model used
    "tokens": Optional[Dict], # {"input": int, "output": int} or None
    "metadata": Dict          # Provider-specific data
}
```

### Exceptions

- `LLMWrapperError` - Base exception
  - `AuthenticationError` - Invalid API key
  - `TimeoutError` - Request timeout
  - `NetworkError` - Connection failed
  - `APIError` - Provider API error
  - `InvalidProviderError` - Unsupported provider

---

## Configuration

Create `api-keys.json` in the project root:

```json
{
    "anthropic": {
        "api_key": "sk-ant-...",
        "default_model": "claude-sonnet-4-20250514"
    },
    "ollama": {
        "api_key": null,
        "default_model": "llama3.2",
        "base_url": "http://localhost:11434"
    }
}
```

---

## Architecture

### Design Pattern: Strategy + Factory

```
LLMWrapper (Facade)
    ├── Creates provider via factory
    └── Delegates to provider

BaseProvider (Abstract)
    ├── ClaudeProvider
    └── OllamaProvider
```

### Key Design Decisions (Method 2)

1. **Specification First**: Complete design before implementation
2. **Abstract Base Class**: Strong provider abstraction
3. **Error Hierarchy**: Custom exceptions for all scenarios
4. **Template Method**: Common API call pattern in BaseProvider
5. **Dependency Injection**: Provider instance injected into wrapper

---

## Testing

### Run All Tests

```bash
pytest test_llm_wrapper.py -v
```

### Run Mocked Tests Only (Fast, Free)

```bash
pytest test_llm_wrapper.py -v -m "not integration"
```

### Run Integration Tests (Costs Money)

```bash
pytest test_llm_wrapper.py -v -m integration
```

### Test Coverage

- **12 mocked tests**: Unit and error handling (free)
- **3 integration tests**: Real API calls (~$0.01)

**Total: 15 tests**

---

## Demo

Run the interactive demo:

```bash
python demo.py
```

Demonstrates:
- Claude API with config loading
- Ollama local API
- Provider switching
- Error handling
- Response normalization

---

## Development Approach (Method 2)

### Phase 1: Specification (20-25 min)

- Complete architectural design
- Define all classes and methods
- Specify error hierarchy
- Plan response normalization
- Document all edge cases

**Output**: SPECIFICATION.md (~800 LOC)

### Phase 2: Implementation (25-30 min)

- Implement according to specification
- Follow design exactly
- Comprehensive error handling
- Full test suite

**Output**: Implementation + tests (~900 LOC)

### Key Characteristics

- **Design First**: Complete spec before coding
- **Comprehensive**: All details planned upfront
- **Structured**: Clear phases (spec → implement)
- **Documentation**: Extensive documentation

---

## File Structure

```
method-2/
├── SPECIFICATION.md         # Complete design document (~800 LOC)
├── llm_wrapper.py          # Implementation (~550 LOC)
├── test_llm_wrapper.py     # Test suite (~450 LOC)
├── demo.py                 # Interactive demo (~180 LOC)
└── README.md               # Documentation (this file)
```

---

## Extending the Wrapper

### Adding a New Provider

1. Create new provider class:

```python
class NewProvider(BaseProvider):
    PROVIDER_NAME = "new_provider"
    DEFAULT_BASE_URL = "https://api.example.com"

    def generate(self, prompt, **kwargs):
        # Implementation
        pass

    def normalize_response(self, raw):
        # Convert to normalized format
        pass

    def _handle_api_call(self, method, url, headers, data):
        # Error handling
        pass
```

2. Update `LLMWrapper.SUPPORTED_PROVIDERS`
3. Add case in `_create_provider()` factory method
4. Add config entry in `api-keys.json`
5. Write tests

---

## Cost Control

### Why So Cheap?

- Most tests are **mocked** (12/15 tests, $0)
- Only 3 real API calls for integration tests (~$0.01)
- Ollama is free (local)
- Test prompts are tiny (5-10 tokens)

### Cost Breakdown

- Mocked tests: **$0.00**
- Claude integration tests: **~$0.01**
- Ollama integration tests: **$0.00** (local)

**Total: ~$0.01** (well under $0.50 budget!)

---

## Comparison: Method 2 vs Other Methods

### Method 2 (Specification-Driven)

**Pros**:
- Complete design before implementation
- Clear architecture and patterns
- Comprehensive documentation
- All edge cases considered upfront

**Cons**:
- More upfront time on specification
- May over-engineer for simple cases
- Harder to adapt during implementation

**Best For**: Complex projects, team environments, long-term maintenance

---

## Performance

- **API Latency**: Depends on provider (1-5 seconds typical)
- **Overhead**: Minimal (<1ms for normalization)
- **Memory**: Low (<10MB)

---

## Troubleshooting

### "Invalid API key"

- Check `api-keys.json` exists in project root
- Verify API key is correct
- Ensure key has necessary permissions

### "Cannot connect to Ollama"

- Start Ollama: `ollama serve`
- Check Ollama is running: `curl http://localhost:11434`
- Pull model: `ollama pull llama3.2`

### "Request timed out"

- Increase timeout: `LLMWrapper(..., timeout=60)`
- Check network connection
- Verify provider API is up

---

## License

MIT License - See project root for details

---

## Credits

**Experiment**: 1.616 - LLM API Wrapper
**Method**: Method 2 (Specification-Driven Development)
**Date**: 2025-10-28
**Providers**: Anthropic Claude, Ollama

---

## Additional Resources

- [Anthropic API Docs](https://docs.anthropic.com/claude/reference)
- [Ollama API Docs](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [SPECIFICATION.md](SPECIFICATION.md) - Complete design document
