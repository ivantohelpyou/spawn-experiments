# Task Specification: Text Summarization with LLM

**Experiment**: 1.613
**Target**: Text summarization using local LLM (llama3.2 via ollama)
**Task**: Create a clean, robust text summarizer wrapper

---

## Requirements

### Core Functionality

The summarizer must provide a simple API for text summarization:

```python
from text_summarizer import TextSummarizer

# Initialize with model
summarizer = TextSummarizer(model="llama3.2")

# Basic summarization
summary = summarizer.summarize(
    text="Long article about AI research...",
    max_words=100
)
# Returns: {"summary": "...", "word_count": 95, "compression_ratio": 0.12}

# Different styles
concise = summarizer.summarize(text="...", max_words=50, style="concise")
detailed = summarizer.summarize(text="...", max_words=200, style="detailed")
bullets = summarizer.summarize(text="...", max_words=100, style="bullet_points")

# Custom temperature
creative = summarizer.summarize(text="...", max_words=100, temperature=0.8)
factual = summarizer.summarize(text="...", max_words=100, temperature=0.1)
```

---

## API Specification

### `TextSummarizer(model="llama3.2")`

Initialize the text summarizer.

**Parameters**:
- `model` (str): LLM model to use (default: "llama3.2")

**Returns**: TextSummarizer instance

**Raises**:
- `RuntimeError`: If ollama is not running or model not available

---

### `summarize(text, max_words=100, style="concise", temperature=0.3) -> dict`

Summarize the given text.

**Parameters**:
- `text` (str): Text to summarize (required)
- `max_words` (int): Maximum summary length in words (default: 100)
- `style` (str): Summary style - "concise", "detailed", or "bullet_points" (default: "concise")
- `temperature` (float): LLM creativity (0.0-1.0, default: 0.3)

**Returns**: Dictionary with:
```python
{
    "summary": str,              # The generated summary
    "word_count": int,           # Actual words in summary
    "compression_ratio": float,  # summary_words / original_words
    "model": str,                # Model used
    "style": str                 # Style used
}
```

**Raises**:
- `ValueError`: If text is None or empty
- `ValueError`: If max_words < 10 or > 1000
- `ValueError`: If style not in ["concise", "detailed", "bullet_points"]
- `ValueError`: If temperature not in [0.0, 1.0]
- `RuntimeError`: If LLM fails to generate summary
- `TimeoutError`: If LLM takes too long (>30 seconds)

**Edge cases to handle**:
- Empty or whitespace-only text
- Very short text (< 20 words) - should return original or minimal summary
- Very long text (> 10,000 words) - should still work or error gracefully
- Text with special characters, code blocks, URLs
- LLM returning empty response
- LLM returning malformed response
- Ollama service not running
- Network errors

---

## Implementation Requirements

### 1. LLM Integration

**Use ollama Python library**:
```python
import ollama

response = ollama.chat(
    model="llama3.2",
    messages=[{
        "role": "user",
        "content": prompt
    }],
    options={"temperature": temperature}
)
```

**Prompt engineering**:
- Clear, specific instructions
- Include max_words constraint
- Specify style requirements
- Request only summary (no preamble)

### 2. Error Handling

Must handle these failure modes:

1. **Ollama not running**
   - Check connection before attempting
   - Clear error message: "Ollama service not running. Start with: ollama serve"

2. **Model not available**
   - Verify model exists
   - Error: "Model 'llama3.2' not found. Pull with: ollama pull llama3.2"

3. **LLM timeout**
   - Set reasonable timeout (30 seconds)
   - Error: "LLM generation timed out after 30 seconds"

4. **LLM returns empty/invalid**
   - Validate response exists
   - Error: "LLM returned empty summary"

5. **Network errors**
   - Handle connection failures
   - Error: "Failed to connect to ollama: {reason}"

6. **Invalid input**
   - Empty text
   - Invalid parameters (max_words, style, temperature)
   - Clear validation messages

### 3. Input Validation

- Check text is not None/empty
- Validate max_words range (10-1000)
- Validate style in allowed list
- Validate temperature in [0.0, 1.0]
- Handle edge case: text shorter than max_words

### 4. Output Processing

- Extract summary from LLM response
- Count words accurately
- Calculate compression ratio
- Return structured dict
- Ensure summary doesn't exceed max_words (truncate if needed)

### 5. Prompt Templates

**Concise style**:
```
Summarize the following text in {max_words} words or less.
Be concise and focus on the most important points.

Text:
{text}

Summary:
```

**Detailed style**:
```
Provide a detailed summary of the following text in {max_words} words or less.
Include key details and main arguments.

Text:
{text}

Summary:
```

**Bullet points style**:
```
Summarize the following text as bullet points. Use {max_words} words or less total.
Format as clear, concise bullet points.

Text:
{text}

Summary:
```

---

## Test Cases

### Test Case 1: Basic Summarization
```python
text = """
Artificial intelligence has made remarkable progress in recent years.
Machine learning algorithms can now perform tasks that were once thought
to require human intelligence, such as image recognition, natural language
processing, and game playing. Deep learning, a subset of machine learning,
has been particularly successful. However, challenges remain, including
the need for large amounts of training data, computational resources,
and concerns about bias and interpretability.
"""

result = summarizer.summarize(text, max_words=50)

# Expected:
# {
#     "summary": "AI has advanced significantly through machine learning and deep learning,
#                 achieving tasks like image recognition and language processing. Challenges
#                 include data requirements, computing needs, and bias concerns.",
#     "word_count": 45-50,
#     "compression_ratio": ~0.5-0.6,
#     "model": "llama3.2",
#     "style": "concise"
# }
```

### Test Case 2: Bullet Points Style
```python
text = "Same AI text as above"
result = summarizer.summarize(text, max_words=50, style="bullet_points")

# Expected format:
# {
#     "summary": "• AI progress in machine learning and deep learning\n
#                 • Success in image recognition and NLP\n
#                 • Challenges: data needs, computing, bias",
#     "word_count": ~30-40,
#     "compression_ratio": ~0.3-0.5,
#     "model": "llama3.2",
#     "style": "bullet_points"
# }
```

### Test Case 3: Very Short Text
```python
text = "AI is advancing rapidly."
result = summarizer.summarize(text, max_words=50)

# Should return original or minimal summary since text is already short
```

### Test Case 4: Error Cases
```python
# Empty text
try:
    summarizer.summarize("")
except ValueError as e:
    assert "empty" in str(e).lower()

# Invalid max_words
try:
    summarizer.summarize(text, max_words=5)
except ValueError as e:
    assert "max_words" in str(e).lower()

# Invalid style
try:
    summarizer.summarize(text, style="invalid")
except ValueError as e:
    assert "style" in str(e).lower()

# Invalid temperature
try:
    summarizer.summarize(text, temperature=1.5)
except ValueError as e:
    assert "temperature" in str(e).lower()
```

---

## Quality Expectations

Based on LLM integration patterns:

- **Method 1**: 70-80/100 (functional but minimal error handling)
- **Method 2**: 88-92/100 (comprehensive prompts, error handling)
- **Method 3**: 82-88/100 (well-tested, good structure)
- **Method 4**: 92-96/100 (strategic testing, optimal balance)

**Expected winner**:
- If summarization is **analytical**: Method 4 (92-96/100)
- If summarization is **creative**: Method 2 (88-92/100)

---

## Success Criteria

1. **Functional**: All 4 implementations work (summarize text successfully)
2. **Accurate**: Summaries preserve key information
3. **Robust**: Handle all error cases gracefully
4. **Fast**: Generate summaries in <5 seconds
5. **Well-tested**: Edge cases and error handling tested

---

## Dependencies

- **ollama**: Python client for ollama API
- **Model**: llama3.2 (or llama3.2:latest)

**Setup**:
```bash
# Install ollama (if not installed)
curl -fsSL https://ollama.com/install.sh | sh

# Start ollama service
ollama serve

# Pull model
ollama pull llama3.2

# Install Python client
pip install ollama
```

---

## Evaluation Notes

### Factual Accuracy
- Does summary preserve main points?
- Are facts correct (not hallucinated)?
- Is key information retained?

### Conciseness
- Does summary meet word count target?
- Is it appropriately compressed?
- No unnecessary verbosity?

### Readability
- Is summary grammatical?
- Is it clear and coherent?
- Is style appropriate?

### Error Handling Quality
- Clear error messages?
- Graceful degradation?
- All edge cases handled?

---

## References

- Ollama Documentation: https://ollama.com/
- Ollama Python Library: https://github.com/ollama/ollama-python
- LLM Integration Finding #11: [Specification-Driven Advantage](../../findings/11-llm-integration-specification-advantage.md)

---

**Status**: Specification complete
**Next**: Write PREDICTIONS.md before any implementation
