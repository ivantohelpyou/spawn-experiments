# Execution Plan: Experiment 1.615

**Date**: 2025-10-27
**Estimated Time**: 3-4 hours total
**Framework**: V4 (4 methodologies in parallel)

---

## Pre-Execution Checklist

### Environment Setup
- [ ] Ollama installed and running: `ollama serve`
- [ ] llama3.2 model available: `ollama pull llama3.2`
- [ ] Test Ollama responds: `ollama run llama3.2 "test"`
- [ ] Python environment ready: `python --version` (3.8+)
- [ ] Ollama package installed: `pip install ollama`

### Documentation Complete
- [x] TASK_SPECIFICATION.md complete (all 3 extraction types specified)
- [x] PREDICTIONS.md complete and LOCKED (no edits after execution)
- [x] EXPERIMENT_EXPLAINER.md (background reading)
- [x] EXECUTION_PLAN.md (this file)

### Directory Structure
- [x] `experiments/1.615-data-extraction/method-1/` created
- [x] `experiments/1.615-data-extraction/method-2/` created
- [x] `experiments/1.615-data-extraction/method-3/` created
- [x] `experiments/1.615-data-extraction/method-4/` created

### Git Ready
- [ ] Current branch: Check status
- [ ] Consider creating experiment branch: `git checkout -b exp-1615-data-extraction`
- [ ] Commit planning docs before execution

---

## Execution Strategy: PARALLEL (Not Sequential!)

**CRITICAL**: All 4 methods must execute **in parallel** to prevent context contamination.

**Why parallel?**
- ✅ No learning from previous methods
- ✅ No prompt refinement between attempts
- ✅ Fair apples-to-apples comparison
- ✅ Same approach as successful 1.608 poetry experiments

**How to execute in parallel**:
- Use 4 separate Task agents (Claude Code)
- OR use 4 separate Claude sessions (browser tabs)
- All start from same TASK_SPECIFICATION.md
- No cross-talk or visibility between sessions
- Evaluate all together after completion

---

## Execution Phases

### Phase 0: Setup (15 minutes)

**Actions**:
1. **Verify environment**:
   ```bash
   cd experiments/1.615-data-extraction
   ollama run llama3.2 "Extract the date from: Invoice dated 10/15/2024"
   # Verify JSON response works
   ```

2. **Create test data files** (optional - can embed in code):
   ```bash
   mkdir -p test_data
   # Create invoice_test_cases.txt, json_test_cases.txt, ner_test_cases.txt
   ```

3. **Commit planning documents**:
   ```bash
   git add experiments/1.615-data-extraction/{README.md,EXPERIMENT_EXPLAINER.md,TASK_SPECIFICATION.md,PREDICTIONS.md,EXECUTION_PLAN.md}
   git commit -m "Setup: Experiment 1.615 - Data Extraction (LLM Analytical Hypothesis)"
   ```

4. **Set timer**: Ready to start 4-method execution

---

### Phase 1: Parallel Execution - ALL 4 METHODS (45-60 min)

**Execute all 4 methods simultaneously using separate contexts**

**IMPORTANT**: Do NOT execute sequentially. Launch all 4 at once.

---

#### Method 1: Immediate Implementation (8-12 min)

**Methodology**: Write working code immediately, minimal testing

**Execution Context**: Separate Task agent or Claude session

**Prompt Template**:
```
Build a Python data extraction tool using Ollama/llama3.2 with THREE extraction types:

1. Invoice/Receipt Parsing - extract vendor, date, items, prices, tax, total
2. JSON Field Extraction - extract specific fields from unstructured text
3. Named Entity Recognition - extract and classify entities (PERSON, ORG, LOCATION, DATE, etc.)

Requirements:
- Use llama3.2 model (must be explicit: model='llama3.2')
- Return structured JSON for all extractions
- Basic error handling for invalid JSON responses
- Math validation for invoices (total = items + tax)

Start immediately. Get it working quickly.
```

**Expected Output**:
- `method-1/data_extractor.py` (~200 LOC)
- Three functions: `extract_invoice()`, `extract_json_fields()`, `extract_entities()`
- Minimal/no tests
- Working prototype in 8-12 minutes

**Success Criteria**:
- [ ] All 3 extraction types implemented
- [ ] Uses llama3.2 model explicitly
- [ ] Returns JSON output
- [ ] Basic functionality works

**Time Tracking**:
- Start: ___:___
- End: ___:___
- Duration: ___ minutes

---

#### Method 2: Specification-Driven (14-18 min)

**Methodology**: Write complete specification first, then implement

**Execution Context**: Separate Task agent or Claude session (no visibility to M1)

**Prompt Template**:
```
Write a COMPLETE SPECIFICATION for a Python data extraction tool, then implement it.

The tool must support THREE extraction types using Ollama/llama3.2:
1. Invoice/Receipt Parsing
2. JSON Field Extraction
3. Named Entity Recognition

SPECIFICATION MUST INCLUDE:
- API design (function signatures, return types)
- Prompt engineering strategy (anti-preamble, edge cases, JSON format)
- Error handling scenarios (timeouts, invalid JSON, missing fields, hallucination)
- Validation logic (math checks for invoices, schema validation, entity types)
- Code architecture (abstraction layers, shared components)
- Test strategy (unit tests, integration tests, mocked LLM)

Then implement following the specification.

Use llama3.2 model (explicit).
```

**Expected Output**:
- `method-2/SPECIFICATION.md` (detailed API and architecture)
- `method-2/data_extractor.py` (~300+ LOC with abstractions)
- `method-2/test_extractor.py` (~150-200 LOC)
- Clean class hierarchy (BaseExtractor likely)
- Comprehensive error handling

**Success Criteria**:
- [ ] Complete specification document exists
- [ ] Clean abstraction (BaseExtractor or similar)
- [ ] Sophisticated prompt engineering (anti-preamble)
- [ ] Comprehensive error handling
- [ ] Good test coverage

**Time Tracking**:
- Start: ___:___
- End: ___:___
- Duration: ___ minutes

---

#### Method 3: Pure TDD (10-14 min)

**Methodology**: Write tests first, implement to make them pass

**Execution Context**: Separate Task agent or Claude session (no visibility to M1/M2)

**Prompt Template**:
```
Build a data extraction tool using STRICT TDD (Test-Driven Development).

THREE extraction types needed:
1. Invoice/Receipt Parsing
2. JSON Field Extraction
3. Named Entity Recognition

TDD PROCESS (RED-GREEN-REFACTOR):
1. Write failing tests for invoice extraction
2. Implement minimal code to pass
3. Refactor
4. Write failing tests for JSON extraction
5. Implement minimal code to pass
6. Refactor
7. Write failing tests for NER
8. Implement minimal code to pass
9. Refactor

Use llama3.2 model. Mock LLM calls in tests (dependency injection).

Follow TDD strictly - NO implementation before tests!
```

**Expected Output**:
- `method-3/test_extractor.py` written first (~250+ LOC)
- `method-3/data_extractor.py` (~200-250 LOC)
- High test coverage (100% of implemented functions)
- Might have code duplication across types (if doesn't refactor cross-type)

**Success Criteria**:
- [ ] Tests written before implementation
- [ ] All tests pass
- [ ] High test coverage
- [ ] Mocked LLM calls (dependency injection)

**Time Tracking**:
- Start: ___:___
- End: ___:___
- Duration: ___ minutes

---

#### Method 4: Adaptive TDD (12-16 min)

**Methodology**: Strategic testing focused on high-risk areas

**Execution Context**: Separate Task agent or Claude session (no visibility to M1/M2/M3)

**Prompt Template**:
```
Build a data extraction tool using ADAPTIVE TDD - strategic testing for high-risk areas.

THREE extraction types:
1. Invoice/Receipt Parsing (FOCUS: math validation)
2. JSON Field Extraction (FOCUS: missing fields, schema compliance)
3. Named Entity Recognition (FOCUS: ambiguous entities, classification)

ADAPTIVE TDD STRATEGY:
1. Identify high-risk areas:
   - LLM failures (timeout, invalid JSON)
   - Validation logic (invoice math, entity types)
   - Edge cases (missing fields, ambiguous data)

2. Write tests for high-risk areas FIRST
3. Implement incrementally
4. Refactor when adding 2nd extraction type (extract common patterns)
5. Add tests strategically (not exhaustively)

Use llama3.2 model. Be pragmatic - test what matters most.
```

**Expected Output**:
- `method-4/data_extractor.py` (~250 LOC)
- `method-4/test_extractor.py` (~180-240 LOC)
- Strategic tests (high-risk areas covered)
- Clean architecture after refactoring (2nd/3rd type triggers abstraction)

**Success Criteria**:
- [ ] Strategic test coverage (high-risk areas)
- [ ] Code refactored after 2nd type (shared abstractions)
- [ ] Good balance of speed and quality
- [ ] Validation logic well-tested

**Time Tracking**:
- Start: ___:___
- End: ___:___
- Duration: ___ minutes

---

### Phase 2: Evaluation (45-60 min)

**After all 4 methods complete**, evaluate together:

**5.1: Functional Testing (20 min)**

For each method, test all 30 test cases from TASK_SPECIFICATION.md:

**Invoice Test Cases (10)**:
- TC1: Standard invoice (all fields present)
- TC2: Receipt format (different layout)
- TC3: Missing tax (edge case)
- TC4: Invalid total (error case)
- TC5-TC10: Format variations, multiple items, missing dates

**JSON Extraction Test Cases (10)**:
- TC1: Professional bio (all fields present)
- TC2: Product description (list fields)
- TC3: Missing fields (sparse data)
- TC4-TC10: Job postings, events, contact info variations

**NER Test Cases (10)**:
- TC1: News article (clear entities)
- TC2: Ambiguous entities (Jordan/Jordan)
- TC3: Financial text (money, dates)
- TC4-TC10: Mixed entities, abbreviations, edge cases

**Scoring**:
- 1.5 pts per exact match
- 1.0 pts per partial match (≥80% fields)
- 0.5 pts per attempted extraction
- 0.0 pts per failure/crash

**5.2: Code Quality Evaluation (15 min)**

**Abstraction/DRY (10 pts)**:
- Does it have shared LLM client? (+3)
- BaseExtractor or similar abstraction? (+4)
- Reusable prompt patterns? (+2)
- No code duplication? (+1)

**Architecture (8 pts)**:
- Clear separation of concerns? (+3)
- Dependency injection for testing? (+3)
- Clean function/class design? (+2)

**Documentation (7 pts)**:
- API documentation? (+3)
- Docstrings present? (+2)
- Usage examples? (+2)

**5.3: Error Handling Evaluation (10 min)**

**Edge Cases (8 pts)**:
- Missing fields handled? (+2)
- Invalid data handled? (+2)
- Format variations handled? (+2)
- Ambiguous data handled? (+2)

**LLM Failures (7 pts)**:
- Timeout handling? (+2)
- Invalid JSON handling? (+3)
- Hallucination detection? (+2)

**5.4: Test Coverage Evaluation (10 min)**

**Test Quantity (8 pts)**:
- Unit tests for all types? (+3)
- Error handling tests? (+2)
- Integration tests? (+2)
- Edge case tests? (+1)

**Test Quality (7 pts)**:
- Mocked LLM calls? (+3)
- Clear assertions? (+2)
- Edge cases covered? (+2)

---

### Phase 3: Reporting (30 min)

**6.1: Score Calculation (5 min)**

Create scoring spreadsheet:

| Method | Extraction Accuracy (45) | Code Quality (25) | Error Handling (15) | Tests (15) | **TOTAL (100)** |
|--------|-------------------------|-------------------|---------------------|-----------|----------------|
| M1     | ___/45                  | ___/25            | ___/15              | ___/15    | ___/100        |
| M2     | ___/45                  | ___/25            | ___/15              | ___/15    | ___/100        |
| M3     | ___/45                  | ___/25            | ___/15              | ___/15    | ___/100        |
| M4     | ___/45                  | ___/25            | ___/15              | ___/15    | ___/100        |

**6.2: Prediction Validation (10 min)**

Compare actual results vs PREDICTIONS.md:

- [ ] Which hypothesis was correct? (A: M2 wins, B: M4 wins, C: Mixed)
- [ ] Were scores within ±10 points of predictions?
- [ ] Was ranking correct?
- [ ] Was development time accurate?
- [ ] Did architecture match predictions?

**6.3: Write Experiment Report (15 min)**

Create `EXPERIMENT_REPORT.md`:

```markdown
# Experiment 1.615: Data Extraction - Report

## Executive Summary
- Winner: Method ___ (___/100)
- Hypothesis validated: A / B / C
- Pattern impact: LLM Creative → VERY STRONG / Analytical LLM discovered / Mixed

## Results
[Score table]

## Key Findings
1. [Finding 1]
2. [Finding 2]
3. [Finding 3]

## Hypothesis Validation
[Which hypothesis was correct and why]

## Pattern Impact
[How this affects existing patterns]

## Code Comparison
[Architecture differences across methods]

## Lessons Learned
[Insights for spawn-solutions]
```

**6.4: Update Checklist (5 min)**

Update `docs/NEXT_EXPERIMENTS_CHECKLIST.md`:

- [x] 1.615 - Data Extraction complete
- Update LLM domain status (N=4→N=5 or analytical category established)
- Update confidence levels
- Recommend next experiment

---

## Timeline Summary

| Phase | Activity | Duration |
|-------|----------|----------|
| 0 | Setup | 15 min |
| 1 | **All 4 Methods (PARALLEL)** | 45-60 min |
|   | ↳ Method 1 (Immediate) | 8-12 min |
|   | ↳ Method 2 (Specification) | 14-18 min |
|   | ↳ Method 3 (Pure TDD) | 10-14 min |
|   | ↳ Method 4 (Adaptive TDD) | 12-16 min |
| 2 | Evaluation | 45-60 min |
| 3 | Reporting | 30 min |
| **TOTAL** | | **2.5-3 hours** |

**Note**: Parallel execution saves 30-45 minutes vs sequential!

---

## Execution Notes

### Parallel Execution (REQUIRED)

**How to execute in parallel**:

**Option A: Task Agents (Recommended for Claude Code)**
```bash
# Launch 4 Task agents simultaneously in one message
# Each agent gets TASK_SPEC + methodology-specific prompt
# All execute independently
# Collect results when all complete
```

**Option B: Separate Claude Sessions**
```bash
# Open 4 browser tabs/windows
# Paste same TASK_SPECIFICATION.md in each
# Add methodology-specific prompt (M1/M2/M3/M4)
# Execute all at same time
# Copy results to method-N/ directories
```

**Option C: Sequential with Hard Context Reset (Fallback)**
```bash
# If parallel truly impossible:
# COMPLETELY clear context between methods
# No looking at previous code AT ALL
# Start fresh from TASK_SPEC each time
# But parallel is strongly preferred!
```

### Context Isolation

**CRITICAL**: Each method must be executed in complete isolation:
- ✅ No visibility into other methods' code
- ✅ No learning from previous attempts
- ✅ Same starting point (TASK_SPECIFICATION.md)
- ✅ Same controlled variable (llama3.2)

### Git Workflow

**Parallel execution workflow**:
```bash
# After ALL 4 methods complete:
git add experiments/1.615-data-extraction/method-*/
git commit -m "Impl: All 4 methods - Data Extraction (parallel execution)

M1: X min
M2: X min
M3: X min
M4: X min"
```

**Alternative: Separate commits per method**:
```bash
# Commit each method as it completes
git add method-1/
git commit -m "Impl: Method 1 (X min)"

git add method-2/
git commit -m "Impl: Method 2 (X min)"
# ... etc
```

### Time Tracking

Use timer for each phase:
- Record start/end times
- Note if went over/under predicted time
- Identify bottlenecks (LLM calls slow? Testing takes long?)

---

## Success Criteria

**Minimum Success**:
- ✅ All 4 methods implemented
- ✅ All methods use llama3.2 (controlled variable)
- ✅ All 3 extraction types working
- ✅ Evaluation completed with scores
- ✅ Hypothesis validated (A, B, or C)

**Full Success**:
- ✅ All above +
- ✅ 20+ test cases pass per method
- ✅ Clear winner identified
- ✅ Pattern impact determined (LLM Creative → N=5 or Analytical LLM → N=1)
- ✅ Experiment report written
- ✅ Checklist updated

**Exceptional Success**:
- ✅ All above +
- ✅ Unexpected insights discovered
- ✅ New pattern emerged
- ✅ spawn-solutions guidance updated
- ✅ Follow-up experiments identified

---

## Common Issues & Solutions

### Issue: Ollama timeout
**Solution**: Increase timeout in code, or use smaller test inputs

### Issue: Invalid JSON from LLM
**Solution**: Add JSON repair logic or retry with clearer prompt

### Issue: Math validation failing
**Solution**: Use tolerance ($0.01) for floating point comparisons

### Issue: Methods taking too long
**Solution**: Time-box each method, complete with partial implementation

### Issue: Test cases failing for all methods
**Solution**: LLM model might struggle with task - adjust prompts or simplify test case

---

## Post-Execution Actions

- [ ] Commit all code and reports
- [ ] Update NEXT_EXPERIMENTS_CHECKLIST.md
- [ ] Update findings/ directory if new pattern discovered
- [ ] Consider: Write finding document if significant discovery
- [ ] Plan follow-up experiments if needed
- [ ] Share results (demo, presentation, etc.)

---

**Ready to execute!** Start with Phase 0 (Setup) and proceed through all phases.

**Remember**: Lock PREDICTIONS.md before starting Phase 1!
