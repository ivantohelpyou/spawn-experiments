# Execution Plan: Experiment 1.613

**Date**: 2025-10-24
**Framework**: V4 (with Predictions and Accountability)

---

## Pre-Execution Checklist

- [x] README.md written
- [x] TASK_SPECIFICATION.md written
- [x] PREDICTIONS.md written (completed BEFORE implementation)
- [x] EXECUTION_PLAN.md written (this file)
- [ ] Ollama installed and running
- [ ] llama3.2 model pulled
- [ ] All 4 methods ready to execute

---

## Prerequisites

### Ollama Setup

```bash
# 1. Install ollama (if not installed)
curl -fsSL https://ollama.com/install.sh | sh

# 2. Start ollama service
ollama serve &

# 3. Pull llama3.2 model
ollama pull llama3.2

# 4. Verify it works
ollama run llama3.2 "Hello"
```

### Python Dependencies

All methods will use:
- `ollama` Python library (auto-installed by uv)

---

## Phase 1-4: Parallel Execution (All 4 Methods)

**Execute all 4 methodologies in parallel using a single message with 4 Task calls**

**Duration**: ~15 minutes (parallel execution)

### Method 1: Immediate Implementation (Manual)

**Prompt**:
```
Create a text summarization wrapper using Method 1 (Immediate Implementation).

**TASK**: Build a TextSummarizer class that uses llama3.2 via ollama.

**SPECIFICATION**: Read experiments/1.613-text-summarization/TASK_SPECIFICATION.md

**METHOD 1 APPROACH (IMMEDIATE)**:
- Write code directly without detailed planning
- Get basic LLM summarization working fast
- Add basic error handling
- Write simple tests
- Focus on functionality over perfection

**DELIVERABLES** in experiments/1.613-text-summarization/method-1/:
- text_summarizer.py (implementation)
- test_text_summarizer.py (basic tests)
- README.md (usage)

**LIBRARY**: ollama (pip install ollama)

**TARGET**: Fast working implementation, don't over-engineer

Return: Timing info and summary
```

### Method 2: Specification-Driven Development

**Prompt**:
```
Create a text summarization wrapper using Method 2 (Specification-Driven).

**TASK**: Build a TextSummarizer class that uses llama3.2 via ollama.

**SPECIFICATION**: Read experiments/1.613-text-summarization/TASK_SPECIFICATION.md

**METHOD 2 APPROACH (SPECIFICATION-DRIVEN)**:
1. Write comprehensive SPECIFICATION.md FIRST
2. Design prompt templates (multiple styles)
3. Plan error handling strategy (7+ LLM failure modes)
4. Design clean API abstraction
5. THEN implement according to spec
6. Write comprehensive tests

**DELIVERABLES** in experiments/1.613-text-summarization/method-2/:
- SPECIFICATION.md (detailed design - write THIS first)
- text_summarizer.py (implementation)
- test_text_summarizer.py (comprehensive tests)
- README.md (usage guide)

**LIBRARY**: ollama (pip install ollama)

**LLM INTEGRATION FOCUS**:
- Sophisticated prompt engineering
- Comprehensive error handling (ollama down, timeout, empty response, etc.)
- Clean abstractions for LLM interaction
- Multiple prompt templates for different styles

**TARGET**: Production-ready, comprehensive implementation

Return: Timing info and summary
```

### Method 3: Pure TDD

**Prompt**:
```
Create a text summarization wrapper using Method 3 (Pure TDD).

**TASK**: Build a TextSummarizer class that uses llama3.2 via ollama.

**SPECIFICATION**: Read experiments/1.613-text-summarization/TASK_SPECIFICATION.md

**METHOD 3 APPROACH (PURE TDD)**:
1. Write failing tests FIRST (RED)
2. Write minimal code to pass tests (GREEN)
3. Refactor for quality (REFACTOR)
4. Repeat for each function

**RED-GREEN-REFACTOR CYCLE**:
- test_summarize_basic → implement basic → refactor
- test_summarize_styles → implement styles → refactor
- test_error_handling → implement errors → refactor
- test_edge_cases → implement edge cases → refactor

**DELIVERABLES** in experiments/1.613-text-summarization/method-3/:
- test_text_summarizer.py (write THIS first - comprehensive)
- text_summarizer.py (implement to pass tests)
- README.md (usage)

**LIBRARY**: ollama (pip install ollama)

**TDD FOCUS**:
- Tests drive error handling (LLM failures, validation)
- Tests verify LLM integration works
- Comprehensive edge case coverage
- Clean code driven by test requirements

**TARGET**: Well-tested, clean implementation

Return: Timing info and summary
```

### Method 4: Adaptive TDD

**Prompt**:
```
Create a text summarization wrapper using Method 4 (Adaptive TDD).

**TASK**: Build a TextSummarizer class that uses llama3.2 via ollama.

**SPECIFICATION**: Read experiments/1.613-text-summarization/TASK_SPECIFICATION.md

**METHOD 4 APPROACH (ADAPTIVE TDD)**:
1. Identify HIGH-RISK areas for LLM integration:
   - Ollama service availability (connection failures)
   - LLM timeouts (>30 seconds)
   - Empty/invalid responses from LLM
   - Model not available
   - Network errors
   - Input validation (empty text, invalid params)

2. Write STRATEGIC tests FIRST for high-risk areas
3. Implement with focus on robust error handling
4. Adaptive: MORE tests where risk is HIGHER, fewer for low-risk

**STRATEGIC TESTING PRIORITIES**:
- HIGH RISK: LLM connection, timeouts, empty responses, service errors
- MEDIUM RISK: Edge cases (very short/long text), parameter validation
- LOW RISK: Word counting, basic string operations (trust Python)

**DELIVERABLES** in experiments/1.613-text-summarization/method-4/:
- test_text_summarizer.py (strategic tests, high-risk focus)
- text_summarizer.py (robust implementation, excellent errors)
- README.md (usage with examples)

**LIBRARY**: ollama (pip install ollama)

**ADAPTIVE TDD FOCUS**:
- Strategic testing of LLM failure modes (highest risk)
- Excellent error messages (user-friendly)
- Clean, minimal code (no over-engineering)
- Optimal balance of coverage and efficiency

**TARGET**: Production-ready with strategic quality focus

Return: Timing info and summary
```

---

## Phase 5: Evaluation

**Duration**: 60 minutes

### Functional Testing

Create `test_all_methods.py` (using uv):

```python
#!/usr/bin/env -S uv run --with ollama python3
# /// script
# dependencies = ["ollama"]
# ///
"""
Side-by-side comparison of all 4 text summarization implementations
"""

# Test cases:
1. Basic summarization (concise style)
2. Detailed style summarization
3. Bullet points style
4. Very short text (<20 words)
5. Very long text (>1000 words)
6. Error: empty text
7. Error: invalid style
8. Error: invalid max_words
9. Error: ollama not running (simulate)
```

### Quality Evaluation

**Factual Accuracy** (score 1-10):
- Does summary preserve key points?
- Are facts correct (not hallucinated)?
- Is information loss minimal?

**Conciseness** (score 1-10):
- Appropriate length?
- No unnecessary verbosity?
- Efficient use of words?

**Readability** (score 1-10):
- Grammatical?
- Clear and coherent?
- Style appropriate?

### Scoring (100 points)

**Functionality (40 pts)**:
- Core API Coverage (15): Basic summarization, multiple styles
- Error Handling (10): LLM failures, validation
- Edge Cases (10): Short/long text, special cases
- API Consistency (5): Clean interface

**Code Quality (30 pts)**:
- Readability (10): Clear, well-organized
- Design (10): Clean abstractions
- No Over-Engineering (5): Appropriate complexity
- Conventions (5): PEP 8 compliance

**Documentation (15 pts)**:
- Module docs (5): Clear purpose
- Method docs (5): All methods documented
- Examples (5): Usage examples

**Testing (15 pts)**:
- Test Coverage (10): Strategic/comprehensive
- Test Quality (5): Good assertions

---

## Phase 6: Comparison and Reporting

**Duration**: 30 minutes

### Key Questions to Answer

1. **Winner**: Which method scored highest?
2. **Analytical vs Creative**: Did Method 4 or Method 2 win?
3. **Prediction accuracy**: How close to predicted scores?
4. **LLM pattern**: Is this creative or analytical?
5. **Error handling**: Which handled LLM failures best?

### Write EXPERIMENT_REPORT.md

Structure:
1. **Executive Summary**
   - Winner and score
   - Key finding: Analytical or creative?
   - Pattern validation

2. **Detailed Scores**
   - All 4 methods scored
   - Breakdown by category

3. **Analytical vs Creative Determination**
   - Evidence for analytical
   - Evidence for creative
   - Conclusion

4. **Prediction Validation**
   - Compare to PREDICTIONS.md
   - Calculate prediction accuracy
   - Identify biases

5. **LLM Task Taxonomy**
   - Where does summarization fit?
   - Implications for future experiments
   - Updated LLM pattern understanding

6. **Lessons Learned**
   - What worked
   - What surprised us
   - Recommendations

---

## Timeline Summary

| Phase | Duration | Type |
|-------|----------|------|
| Documentation | COMPLETE | Manual |
| Methods 1-4 (parallel) | 15 min | Task agents |
| Evaluation | 60 min | Manual |
| Report | 30 min | Manual |
| **TOTAL** | ~105 min | - |

---

## Success Criteria

- [ ] All 4 implementations work (summarize text successfully)
- [ ] All handle LLM errors gracefully
- [ ] Winner identified with clear score difference
- [ ] Analytical vs creative determination made
- [ ] Predictions validated
- [ ] Pattern understanding updated

---

## Post-Experiment

1. Commit all code
2. Update docs/NEXT_EXPERIMENTS_CHECKLIST.md
3. Update LLM task taxonomy understanding
4. Plan next experiment (1.614 Code Generation or 1.615 Data Extraction)

---

**Status**: Execution plan complete
**Next**: Verify ollama is running, then execute all 4 methods in parallel
**Remember**: Do NOT reference PREDICTIONS.md during implementation - only during evaluation
