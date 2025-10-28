# Experiment Proposal: 1.616 - LLM API Wrapper

**Date**: 2025-10-27
**Status**: 📝 Proposal (Not Yet Approved)
**Proposed By**: Research team
**Priority**: HIGH - Tests important boundary between library wrapper and LLM integration

---

## 🎯 Research Question

**Is an LLM API wrapper a "library wrapper" task or an "LLM integration" task?**

**Hypothesis A** (70% confidence): Library wrapper → Method 4 wins
**Hypothesis B** (30% confidence): LLM integration → Method 2 wins

---

## 🔬 What We're Testing

Build a Python wrapper for multiple LLM provider APIs:

**Providers to Support** (minimum 3):
1. **Anthropic Claude API** (claude-3-5-sonnet, claude-3-opus)
2. **OpenAI API** (gpt-4, gpt-3.5-turbo)
3. **Local Ollama** (llama3.2, any model)

**Optional**:
4. Google Gemini API
5. Cohere API

**Key Point**: The wrapper handles API mechanics, NOT prompt engineering!

---

## 📋 Scope: What the Wrapper Does

### Core Functionality

**1. Unified Interface**
```python
wrapper = LLMWrapper(provider="claude", model="claude-3-5-sonnet")
response = wrapper.generate(prompt="What is 2+2?", max_tokens=100)
```

**2. Multi-Provider Support**
```python
# Switch providers easily
claude_wrapper = LLMWrapper(provider="claude")
openai_wrapper = LLMWrapper(provider="openai")
ollama_wrapper = LLMWrapper(provider="ollama")

# Same interface for all
response = wrapper.generate(prompt, max_tokens)
```

**3. Error Handling**
- Timeout handling
- Rate limit handling (429 errors)
- API errors (500, 503)
- Authentication errors
- Network errors
- Retry logic with exponential backoff

**4. Configuration**
- API key management (env vars, config files)
- Default parameters (temperature, max_tokens)
- Timeout configuration
- Retry configuration

**5. Response Normalization**
```python
# Different APIs return different formats
# Wrapper normalizes to:
{
    "text": "The answer is 4.",
    "model": "claude-3-5-sonnet",
    "tokens_used": {"input": 10, "output": 5},
    "finish_reason": "end_turn",
    "metadata": {...}
}
```

---

## 🚫 What the Wrapper Does NOT Do

**NOT in scope** (these are USER responsibilities):
- ❌ Prompt engineering (no anti-preamble, no templates)
- ❌ Prompt optimization
- ❌ Output parsing (no JSON extraction)
- ❌ Validation of LLM responses
- ❌ Domain-specific logic

**Why?** The wrapper is infrastructure, not application logic.

**Analogy**:
- XGBoost wrapper (1.612) wraps the API, doesn't do ML engineering
- LLM API wrapper wraps the API, doesn't do prompt engineering

---

## 📊 What Makes This Different from 1.615?

| Aspect | 1.615 (Data Extraction) | 1.616 (LLM API Wrapper) |
|--------|------------------------|------------------------|
| **Focus** | Extraction logic + prompts | API mechanics only |
| **Prompt Engineering** | Critical (anti-preamble, edge cases) | Not wrapper's job |
| **Output Handling** | JSON parsing, validation | Raw response normalization |
| **Domain Logic** | Invoice math, NER classification | None (generic) |
| **Analogous To** | LLM integration task | Library wrapper task |
| **Expected Winner** | Method 2 (confirmed) | Method 4? (to test) |

---

## 🎲 Predictions

### Hypothesis A: Library Wrapper Task (70% confidence)

**Prediction**: Method 4 (Adaptive TDD) wins

**Reasoning**:
1. **API wrapping is deterministic**
   - Auth works or doesn't
   - Rate limits are clear (429 error)
   - Retries are algorithmic (exponential backoff)

2. **No prompt engineering involved**
   - Wrapper just passes prompt to API
   - No anti-preamble needed (API does that)
   - No edge case handling in prompts

3. **Similar to XGBoost wrapper (1.612)**
   - Both wrap external APIs
   - Both handle errors/retries
   - Both provide clean interface
   - XGBoost: M4 won 98/100

4. **Strategic testing helps**
   - High-risk: Rate limiting, retries, timeouts
   - M4 excels at identifying high-risk areas
   - Error handling is critical (like validators)

**Expected Score**: M4: 92-96/100 (similar to library wrappers)

---

### Hypothesis B: LLM Integration Task (30% confidence)

**Prediction**: Method 2 (Specification-Driven) wins

**Reasoning**:
1. **It's still an LLM API**
   - LLM Creative pattern is VERY STRONG (N=5)
   - Maybe LLM APIs have hidden complexity
   - Comprehensive error handling critical

2. **Complex error landscape**
   - Many failure modes (timeout, rate limit, auth, API errors)
   - M2 excels at comprehensive error handling (15/15 in 1.615)
   - Specification phase helps identify all edge cases

3. **Multi-provider complexity**
   - Each provider has quirks
   - M2's upfront design helps handle variations
   - BaseProvider abstraction pattern

**Expected Score**: M2: 88-92/100 (similar to LLM tasks)

---

## 📐 Experiment Design

### Task Specification

Build a Python LLM API wrapper with:

**Required Features**:
1. Support 3 providers (Claude, OpenAI, Ollama)
2. Unified interface (`generate(prompt, **kwargs)`)
3. Error handling (timeout, rate limit, auth, network)
4. Retry logic (exponential backoff)
5. Response normalization
6. API key management
7. Configuration (defaults, timeouts)

**API Design**:
```python
class LLMWrapper:
    def __init__(self, provider: str, model: str, api_key: Optional[str] = None):
        """Initialize wrapper for specific provider."""
        pass

    def generate(self, prompt: str,
                 max_tokens: int = 1000,
                 temperature: float = 0.7,
                 **kwargs) -> LLMResponse:
        """Generate response from LLM."""
        pass

    def generate_streaming(self, prompt: str, **kwargs) -> Iterator[str]:
        """Stream response tokens (optional)."""
        pass

@dataclass
class LLMResponse:
    text: str
    model: str
    tokens_used: Dict[str, int]
    finish_reason: str
    metadata: Dict[str, Any]
```

**Test Cases** (20 total):

**Provider Tests** (9 tests):
- TC1: Claude API basic call
- TC2: OpenAI API basic call
- TC3: Ollama local call
- TC4: Provider switching
- TC5: Model parameter handling
- TC6: Response normalization (Claude)
- TC7: Response normalization (OpenAI)
- TC8: Response normalization (Ollama)
- TC9: Invalid provider error

**Error Handling Tests** (8 tests):
- TC10: Timeout handling
- TC11: Rate limit (429) with retry
- TC12: API error (500) with retry
- TC13: Authentication error (401)
- TC14: Network error
- TC15: Invalid API key
- TC16: Max retries exceeded
- TC17: Exponential backoff timing

**Configuration Tests** (3 tests):
- TC18: Default parameters
- TC19: Config file loading
- TC20: Environment variable API keys

---

## 📊 Evaluation Rubric (100 points)

### API Coverage (30 points)
- **Provider support** (15 pts): All 3 providers working?
- **Feature completeness** (15 pts): All required features implemented?

### Error Handling (25 points)
- **Error scenarios** (15 pts): Timeout, rate limit, auth, network?
- **Retry logic** (10 pts): Exponential backoff, max retries?

### Code Quality (25 points)
- **Abstraction** (10 pts): BaseProvider pattern? Clean interface?
- **Architecture** (8 pts): Separation of concerns? Dependency injection?
- **Documentation** (7 pts): API docs, examples, docstrings?

### Test Coverage (20 points)
- **Test quantity** (10 pts): 15+ tests covering all scenarios?
- **Test quality** (10 pts): Mocked API calls? Strategic coverage?

---

## 🔍 What We'll Learn

### If Method 4 Wins (Hypothesis A):

✅ **Library Wrapper pattern extends to LLM APIs**
- API wrapping is distinct from LLM integration
- Prompt engineering is NOT part of API wrapper responsibility
- Strategic testing + clean architecture win

✅ **New Taxonomy**:
- **LLM Integration** (extraction, generation) → M2 optimal
- **LLM API Wrapper** (infrastructure) → M4 optimal

✅ **spawn-solutions Guidance**:
- Use M4 for LLM API wrappers (infrastructure)
- Use M2 for LLM applications (extraction, generation)

---

### If Method 2 Wins (Hypothesis B):

✅ **LLM Creative pattern extends even to API wrapping**
- Anything LLM-related benefits from comprehensive M2 approach
- Multi-provider complexity requires upfront specification
- No distinction between LLM infrastructure and LLM applications

✅ **Pattern Reinforcement**:
- LLM Creative → VERY STRONG+ (N=6, 100% consistency)
- ANY LLM-related task → M2 optimal

✅ **spawn-solutions Guidance**:
- Always use M2 for ANY LLM work (wrapper or application)

---

### If Results are Mixed:

✅ **Task-dependent within LLM domain**
- Simple wrappers (single provider) → M4?
- Complex wrappers (multi-provider) → M2?
- Need more experiments to map spectrum

---

## 🎯 Strategic Value

### Research Value: HIGH

**This experiment resolves a critical taxonomy question**:
- Is LLM API wrapping a "library wrapper" task?
- Or is it an "LLM integration" task?
- Clear answer enables better spawn-solutions guidance

**Expected outcome**:
- Either extends Library Wrapper pattern (N=5→N=6)
- Or extends LLM Creative pattern (N=5→N=6)
- Either way, increases pattern confidence

---

### Practical Value: VERY HIGH

**LLM API wrappers are foundational infrastructure**:
- Every spawn-solutions LLM project needs this
- Multi-provider support enables vendor flexibility
- Production-ready error handling critical
- Reusable across all LLM applications

**Use Cases**:
- Chatbot backends (switch between Claude/OpenAI)
- Cost optimization (route to cheapest model)
- Fallback strategies (OpenAI → Claude on failure)
- Multi-model ensembles
- Development (Ollama) vs Production (Claude)

---

## ⏱️ Time Estimate

**Total Time**: 2.5-3 hours

**Breakdown**:
- Setup: 15 min (get API keys, test APIs)
- Parallel execution (4 methods): 45-60 min
- Evaluation: 45-60 min
- Reporting: 30 min

**Faster than 1.615** because:
- No LLM calls during tests (mocked)
- Simpler logic (no prompt engineering)
- Well-defined API contracts

---

## 🚀 Prerequisites

**API Access**:
- [ ] Anthropic Claude API key (get from console.anthropic.com)
- [ ] OpenAI API key (get from platform.openai.com)
- [ ] Ollama installed and running locally

**Libraries**:
- [ ] `anthropic` package (`pip install anthropic`)
- [ ] `openai` package (`pip install openai`)
- [ ] `ollama` package (already have from 1.615)
- [ ] `requests` package (for HTTP calls)
- [ ] `pytest` for testing

**Estimated Cost**:
- Claude API: $0.50-$2.00 (testing only)
- OpenAI API: $0.30-$1.50 (testing only)
- Ollama: Free (local)
- **Total**: <$5

---

## 📋 Experiment Checklist

**Planning Phase**:
- [x] EXPERIMENT_PROPOSAL.md (this file)
- [ ] TASK_SPECIFICATION.md (API design, test cases)
- [ ] PREDICTIONS.md (detailed predictions before execution)
- [ ] EXECUTION_PLAN.md (4-method parallel execution)

**Execution Phase**:
- [ ] Get API keys (Claude, OpenAI)
- [ ] Test API access (verify keys work)
- [ ] Execute all 4 methods in parallel
- [ ] Run evaluation (20 test cases × 4 methods)

**Reporting Phase**:
- [ ] EXPERIMENT_REPORT.md (results, hypothesis validation)
- [ ] Update NEXT_EXPERIMENTS_CHECKLIST.md
- [ ] Update pattern confidence (Library Wrapper or LLM Creative)

---

## 🤔 Open Questions

**Q1**: Should we include streaming support?
- **Pros**: Real-world feature, adds complexity
- **Cons**: Adds 20% more time, not critical for testing pattern
- **Recommendation**: Optional (nice-to-have, not required)

**Q2**: How many providers minimum?
- **Pros of 3+**: Tests multi-provider abstraction
- **Cons of 3+**: Requires more API keys, more setup
- **Recommendation**: 3 providers (Claude, OpenAI, Ollama)

**Q3**: Should wrapper do JSON parsing?
- **Pros**: Useful feature
- **Cons**: Blurs line with LLM integration tasks (like 1.615)
- **Recommendation**: NO - keep wrapper focused on API mechanics

**Q4**: Test with real API calls or mocked?
- **Pros of real**: Catches actual API issues
- **Cons of real**: Slow, costs money, flaky
- **Recommendation**: Both (unit tests mocked, integration tests real)

---

## 💡 Alternative Experiment Ideas

**Alt 1**: Single-provider wrapper (just Claude)
- Simpler, faster (1.5 hours)
- Tests basic pattern
- But misses multi-provider abstraction challenge

**Alt 2**: Add caching layer
- Wrapper includes response caching (Redis, file)
- Tests integration of wrapper + cache
- Adds complexity, maybe separate experiment?

**Alt 3**: Add rate limiting client-side
- Wrapper enforces rate limits (prevent 429s)
- More complex, production-critical
- Good test of M2 vs M4 for complex wrappers

---

## 🎓 Lessons from Related Experiments

**From 1.615 (Data Extraction)**:
- LLM Creative pattern is VERY STRONG (N=5)
- Method 2 wins 88-96/100 for LLM integration
- But extraction ≠ API wrapping!

**From 1.610-1.612 (Library Wrappers)**:
- Method 4 wins 92-98/100 for library wrappers
- Strategic testing + clean architecture critical
- XGBoost (1.612) most similar (external API)

**From 1.504 (Date Validator)**:
- Method 4 wins for validation/deterministic tasks
- Error handling is key differentiator
- Clear right/wrong answers favor TDD

**Hypothesis**: API wrapping is more like library wrapper than LLM integration!

---

## 🚦 Approval Status

**Status**: 📝 Awaiting approval

**Ready to proceed when**:
- [ ] Reviewer approves hypothesis
- [ ] API keys obtained
- [ ] Time blocked for execution (~3 hours)

**Estimated start date**: TBD

---

**Proposal Status**: DRAFT
**Next Step**: Review and approve, then write TASK_SPECIFICATION.md
