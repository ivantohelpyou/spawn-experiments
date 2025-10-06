# Experiment 1.609: Intent Classifier with Prompt Quality Study

**Date**: 2025-10-06
**Status**: 🔬 Ready to Execute
**Type**: Dual-Purpose - New Feature + Finding #09 Validation
**Series**: 1.6XX Ollama Integration

---

## Purpose

### Primary: Build Intent Classifier
Create a function that classifies user intent from natural language queries, demonstrating practical chatbot/CLI component.

### Secondary: Validate Finding #09 Domain Generalization
Test whether prompt engineering principles discovered in creative tasks (haiku) apply to analytical tasks (intent classification).

**Finding #09 Claims**: "Prompt engineering is a universal force multiplier"
**Current Evidence**: N=1 domain (poetry/creative writing)
**This Experiment Tests**: Does it generalize to analytical/classification tasks?

---

## Task Description

### Function Specification

**Name**: `classify_intent(query: str, intents: List[str]) -> IntentResult`

**Input**:
- `query`: Natural language user query (string)
- `intents`: List of possible intent categories (List[str])

**Output**: `IntentResult` with:
- `intent`: Classified intent (one from the list)
- `confidence`: Confidence score (0.0-1.0)
- `entities`: Extracted entities (dict, optional)
- `reasoning`: Brief explanation (string, optional)

**Examples**:
```python
# Example 1: Weather query
result = classify_intent(
    query="What's the weather like today?",
    intents=["weather", "news", "calendar", "search", "chat"]
)
# Expected: IntentResult(intent="weather", confidence=0.95, entities={"time": "today"})

# Example 2: Task management
result = classify_intent(
    query="Add buy milk to my todo list",
    intents=["todo_add", "todo_list", "todo_complete", "calendar", "reminder"]
)
# Expected: IntentResult(intent="todo_add", confidence=0.98, entities={"task": "buy milk"})

# Example 3: Ambiguous query
result = classify_intent(
    query="What time is it?",
    intents=["time", "alarm", "timer", "calendar"]
)
# Expected: IntentResult(intent="time", confidence=0.90)
```

**Technical Requirements**:
- Ollama integration (llama3.2 model)
- Mock support for testing (dependency injection)
- Validation: Returned intent must be from provided list
- Error handling: Empty query, empty intent list, LLM timeout
- Confidence calibration: Realistic scores (not always 0.99)

---

## Experimental Design: 2×4 Prompt Quality Study

### Two LLM Prompt Levels (NEW: Embedded in Code)

**Level A: Baseline (Minimal)**
```python
prompt = f"""
Classify this query into one of these intents: {intents}

Query: {query}

Return only the intent name.
"""
```

**Level B: Optimized (Haiku Principles Applied)**

Applies prompt engineering principles from Finding #09:
1. **Clear structure**: Explicit rules and format
2. **Multiple diverse examples**: 3+ examples from different domains
3. **Meta-structure**: Shows pattern with variables
4. **Quality criteria**: Defines good classification
5. **Error case handling**: Ambiguous queries, edge cases

```python
prompt = f"""
You are an intent classification system. Classify the user query into exactly one of the provided intents.

AVAILABLE INTENTS:
{format_intents_with_descriptions(intents)}

CLASSIFICATION RULES:
- Choose the single best matching intent
- Return confidence score (0.0-1.0)
- Extract key entities mentioned
- For ambiguous queries, choose most likely intent

EXAMPLES:

Example 1 - Weather domain:
Query: "What's the weather like today?"
Intents: [weather, news, calendar, search, chat]
Result: intent=weather, confidence=0.95, entities={{"time": "today"}}

Example 2 - Task management:
Query: "Add buy milk to my list"
Intents: [todo_add, todo_list, todo_complete, reminder]
Result: intent=todo_add, confidence=0.98, entities={{"task": "buy milk"}}

Example 3 - Ambiguous query:
Query: "Set something for tomorrow"
Intents: [alarm, reminder, calendar, todo_add]
Result: intent=reminder, confidence=0.70, entities={{"time": "tomorrow"}}

META-STRUCTURE:
Query: [Any user input about X]
Intents: [List of possible intents including Y]
Result: intent=Y (best match), confidence=C (0.0-1.0), entities={{extracted from X}}

USER QUERY: {query}
AVAILABLE INTENTS: {intents}

OUTPUT FORMAT (JSON):
{{
  "intent": "chosen_intent",
  "confidence": 0.0-1.0,
  "entities": {{}},
  "reasoning": "brief explanation"
}}
"""
```

### Four Methodologies (Standard)

1. **Method 1**: Immediate Implementation
2. **Method 2**: Specification-Driven Development
3. **Method 3**: Test-Driven Development (TDD)
4. **Method 4**: Adaptive TDD

**Total**: 2 prompt levels × 4 methodologies = **8 implementations**

---

## Validation of Finding #09

### Hypothesis

If Finding #09 generalizes (prompt engineering is universal):
- **Level B implementations** will be faster to develop (20-35% speedup)
- **Level B code** will have higher quality (+3 to +7 points)
- **Level B outputs** will have better accuracy on test queries
- **Effect will occur across all 4 methodologies** (universal)

### Success Criteria

**Finding #09 VALIDATES if**:
1. ✅ 3+ methodologies show faster development with Level B
2. ✅ Speed improvement: 15-40% (within margin of 22-36%)
3. ✅ 3+ methodologies show higher code quality with Level B
4. ✅ Quality improvement: +3 to +10 points
5. ✅ Classification accuracy measurably better with Level B

**Finding #09 REFINES to "Creative Task Specific" if**:
1. ⚠️ No speed improvements (or regressions)
2. ⚠️ No code quality improvements
3. ⚠️ Classification accuracy similar or worse

**New Discovery if**:
- ✨ Analytical tasks respond differently to prompt optimization
- ✨ Different methodology-prompt interactions than poetry
- ✨ New prompt principles emerge for classification tasks

---

## Key Differences from 1.608.C Design

### ✅ Fixes Applied

1. **Variable isolation**: We're testing LLM prompt quality (Variable B), not task specification quality (Variable A)
   - All 8 implementations get the SAME task description
   - Only the LLM prompts IN THE CODE differ between Level A and B

2. **Domain generalization**: Tests creative (haiku) vs analytical (classification)
   - If principles work in both → likely universal
   - If not → domain-specific, refine Finding #09

3. **Efficiency**: 8 implementations instead of 16
   - 2 levels (meaningful difference) vs 4 levels (diminishing returns)
   - Faster to execute, clearer signal

4. **Method 2 confound resolved**: Task spec is constant
   - Method 2 does its own specification phase (as expected)
   - Prompt quality variation happens in generated code, not input spec

---

## Execution Protocol

### Phase 1: Preparation (30 minutes)

1. **Create two prompt templates**:
   - Level A: Minimal baseline
   - Level B: Optimized with haiku principles

2. **Define test dataset** (20 queries across 5 domains):
   - Weather (4 queries)
   - Task management (4 queries)
   - Calendar/time (4 queries)
   - Search/information (4 queries)
   - Ambiguous/edge cases (4 queries)

3. **Define intent taxonomies** (3 different taxonomies for diversity):
   - Personal assistant: [weather, calendar, todo, reminder, search, chat]
   - Smart home: [lights, temperature, security, media, schedule]
   - E-commerce: [search_product, add_cart, checkout, track, support]

4. **Set up parallel execution**:
   - 8 Task agents (Level A: M1/M2/M3/M4, Level B: M1/M2/M3/M4)
   - Isolated environments (clean room protocol)

### Phase 2: Parallel Execution (1.5-2.5 hours)

1. **Launch 8 implementations simultaneously**
2. **Level A agents** get task with baseline prompt instruction
3. **Level B agents** get task with optimized prompt instruction
4. **Monitor timing** and collect completion data
5. **Ensure all 8 complete** successfully

### Phase 3: Evaluation (2-3 hours)

**Code Quality Assessment** (0-100 rubric):
- Architecture (0-20): Structure, modularity, testability
- Error handling (0-20): Input validation, LLM errors, edge cases
- Testing (0-20): Coverage, mocking strategy, test quality
- Documentation (0-20): Docstrings, comments, examples
- Code clarity (0-20): Readability, naming, simplicity

**Classification Accuracy Testing**:
- Run all 8 implementations against 20 test queries
- Measure accuracy (correct intent classification)
- Measure confidence calibration (realistic scores)
- Compare Level A vs Level B accuracy

**Timing Analysis**:
- Development time per implementation
- Compare Level A vs Level B (% difference)
- Compare across methodologies

### Phase 4: Finding #09 Validation (1-2 hours)

**Analysis Questions**:
1. Did Level B implementations develop faster?
2. Did Level B code score higher quality?
3. Did Level B classify more accurately?
4. Was the effect universal (all methodologies)?
5. Do haiku prompt principles generalize to classification?

**Outcomes**:
- ✅ **Validated**: Update Finding #09 to "Validated across creative + analytical domains"
- ⚠️ **Refined**: Update Finding #09 to "Creative task specific" or "Methodology dependent"
- ✨ **New Finding**: Document novel discovery about prompt engineering patterns

---

## Deliverables

### Code Artifacts
- [ ] 8 complete implementations (Level A×4 + Level B×4)
- [ ] Test dataset (20 queries, 3 taxonomies)
- [ ] Evaluation scripts (accuracy measurement, comparison tools)
- [ ] Working CLI demo (best implementation)

### Documentation
- [ ] EXPERIMENT_1609_REPORT.md (primary deliverable)
- [ ] Finding #09 update (validated/refined status)
- [ ] Prompt engineering best practices (if validated)
- [ ] Intent classification comparison (8-way analysis)

### Research Outputs
- [ ] Validation decision for Finding #09
- [ ] Domain generalization analysis
- [ ] Prompt engineering principles (refined for analytical tasks)
- [ ] Methodology-prompt interaction patterns

---

## Expected Outcomes

### Scenario A: Finding #09 Validates
**Level B shows improvements across metrics**

**Result**:
- Finding #09 → ✅ **VALIDATED** (Creative + Analytical domains)
- Confidence: High
- Universal prompt engineering principles confirmed
- Publish best practices guide

**Next Steps**:
- Apply principles to 1.610, 1.611, etc.
- Consider prompt quality as standard variable in experiments
- Framework enhancement: Include prompt optimization guidance

### Scenario B: Finding #09 Domain-Specific
**Level B shows no improvement or mixed results**

**Result**:
- Finding #09 → ⚠️ **CREATIVE TASK SPECIFIC**
- Confidence: Moderate-High (N=2 domains)
- Haiku principles don't generalize to classification
- Document domain-specific prompt strategies

**Next Steps**:
- Develop analytical task prompt principles separately
- Test creative principles on 1.610 (fact checker) to confirm boundary
- Framework: Separate guidance by task type

### Scenario C: New Discovery
**Unexpected patterns emerge**

**Possible Findings**:
- Analytical tasks need different prompt structures
- Methodology-prompt interactions (e.g., M2 benefits more than M1)
- Classification-specific prompt principles
- Quality-speed tradeoffs differ from creative tasks

**Next Steps**:
- Document new finding
- Design follow-up experiments
- Refine prompt engineering taxonomy

---

## Success Metrics

### Primary (Finding #09 Validation)
- Clear comparison: Level A vs Level B across 4 methodologies
- Quantitative: Speed %, quality points, accuracy %
- Decision: Validate, refine, or reject Finding #09

### Secondary (Intent Classifier Quality)
- Working implementations: 8/8 complete
- Classification accuracy: >80% on test queries
- Real-world utility: Usable in chatbot/CLI systems

### Tertiary (Research Value)
- Domain generalization insights
- Prompt engineering principle refinement
- Methodology-task-prompt interaction patterns

---

## Risk Mitigation

### Risk 1: Classification Task Too Easy
**Mitigation**: Include ambiguous queries in test set (e.g., "Set something for tomorrow")

### Risk 2: Prompt Quality Hard to Control
**Mitigation**: Provide explicit prompt templates in task description, agents follow instructions

### Risk 3: LLM Variance Obscures Signal
**Mitigation**: N=20 test queries per implementation, statistical analysis

### Risk 4: All Implementations Similar
**Mitigation**: If no difference, indicates task constraints dominate (valid finding)

---

## Timeline

**Total Estimated Time**: 5-8 hours

**Breakdown**:
- Preparation: 30 min
- Parallel execution: 1.5-2.5 hours (longest single task)
- Evaluation: 2-3 hours
- Analysis & validation: 1-2 hours

**Can be completed in single session or split**

---

## Related Experiments & Findings

- **1.608**: Story-to-Haiku Converter (where Finding #09 discovered)
- **1.608.A**: Iambic Pentameter (Method 2 won, creative domain)
- **1.608.B**: Limerick Generator (Method 2 won, creative domain)
- **1.608.C**: Progressive Prompt Enhancement (ON HOLD - design issues)
- **Finding #09**: Prompt Engineering as Force Multiplier (target of validation)
- **Finding #13**: Wrapper Quality Affects LLM Output (mechanism)
- **Finding #14**: Example Bias in LLM Prompts (informs Level B design)

---

## Technical Requirements

### Ollama Setup
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Start service
ollama serve &

# Pull required model
ollama pull llama3.2  # 2GB - fast, capable
```

### Python Dependencies
```bash
pip install ollama pytest
```

### Mock Strategy (for testing)
```python
# Dependency injection for testability
def classify_intent(query, intents, llm_client=None):
    if llm_client is None:
        llm_client = ollama

    response = llm_client.generate(
        model='llama3.2',
        prompt=build_prompt(query, intents)
    )
    return parse_response(response)

# Tests use mocks
mock_llm = Mock()
mock_llm.generate.return_value = {...}
result = classify_intent("test", ["intent1"], llm_client=mock_llm)
```

---

## Expected Research Impact

### If Finding #09 Validates
**High Impact**: Universal prompt engineering principles established
- Actionable for practitioners
- Framework enhancement justified
- Publication-worthy controlled study

### If Finding #09 Refines
**Medium Impact**: Domain-specific strategies documented
- Creative vs analytical task guidance
- Methodology-task-prompt taxonomy
- Still valuable for practitioners

### Either Way
**Value**: New working tool (intent classifier)
**Value**: Rigorous validation methodology demonstrated
**Value**: Foundation for future prompt engineering research

---

**Experiment Status**: 🔬 Ready to Execute

**Next Steps**:
1. Review this setup
2. Prepare prompt templates (Level A and B)
3. Define test dataset (20 queries)
4. Execute 8 parallel implementations
5. Evaluate and validate Finding #09

---

*Prepared*: 2025-10-06
*Experiment Series*: 1.6XX (Ollama Integration)
*Purpose*: Intent classifier + Finding #09 domain generalization validation
