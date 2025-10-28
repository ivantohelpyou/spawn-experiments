# Experiment 1.615: Data Extraction - Design Explainer

**Date**: 2025-10-27
**Status**: Planning Phase
**Purpose**: Help design this experiment before execution

---

## 🤔 The Central Question

**Do "analytical" LLM tasks exist, or are ALL LLM tasks inherently creative?**

### What We Know So Far

**LLM Creative Tasks Pattern: ROBUST (N=4)**
- Poetry generation: Haiku (95/100), Iambic (88/100), Limerick (92/100)
- Text summarization: 96/100
- **Winner**: Method 2 (Specification-Driven) wins 88-96/100
- **Why M2 wins**: Comprehensive error handling, sophisticated prompts, clean abstraction

### What We're Testing

Data extraction seems like it could be "analytical" because:
- ✓ Clear right/wrong answers (unlike poetry which is subjective)
- ✓ Deterministic output format (JSON, structured data)
- ✓ Rule-based extraction logic (find dates, extract numbers)
- ✓ Validation is objective (did you extract the right fields?)

But it might still be "creative" because:
- ✓ Requires judgment calls (is "Dr. Smith" a person or organization?)
- ✓ Handles ambiguity (what date format is "3/4/25"?)
- ✓ Synthesizes information (combining related fields)
- ✓ Prompting quality matters (how you ask affects what you get)

---

## 📊 Possible Data Extraction Task Types

### Option 1: JSON Extraction from Unstructured Text

**Input**: Plain text (article, email, document)
**Output**: Structured JSON with specific fields

**Example**:
```
Input text:
"John Smith joined Acme Corp as CEO on January 15, 2024.
The company is headquartered in San Francisco, CA."

Output JSON:
{
  "person": "John Smith",
  "company": "Acme Corp",
  "role": "CEO",
  "date": "2024-01-15",
  "location": "San Francisco, CA"
}
```

**Evaluation**: Exact match vs ground truth
**Analytical score**: ⭐⭐⭐⭐ (clear right answers)
**Creative score**: ⭐⭐ (some judgment in entity classification)

---

### Option 2: Named Entity Recognition (NER)

**Input**: Text with mixed entities
**Output**: Categorized entities (PERSON, ORG, LOCATION, DATE, etc.)

**Example**:
```
Input: "Apple announced the iPhone 15 in Cupertino on September 12, 2023."

Output:
- Apple → ORGANIZATION
- iPhone 15 → PRODUCT
- Cupertino → LOCATION
- September 12, 2023 → DATE
```

**Evaluation**: Precision/recall on entity classification
**Analytical score**: ⭐⭐⭐ (taxonomy is defined)
**Creative score**: ⭐⭐⭐ (ambiguous cases: "Apple" could be fruit or company)

---

### Option 3: Invoice/Receipt Parsing

**Input**: Invoice text or semi-structured data
**Output**: Structured fields (vendor, total, line items, dates)

**Example**:
```
Input:
"INVOICE
Acme Supplies Inc.
Date: 10/15/2024
Item: Office Chair - $299.99
Item: Desk Lamp - $49.99
Tax: $35.00
TOTAL: $384.98"

Output JSON:
{
  "vendor": "Acme Supplies Inc.",
  "date": "2024-10-15",
  "items": [
    {"name": "Office Chair", "price": 299.99},
    {"name": "Desk Lamp", "price": 49.99}
  ],
  "tax": 35.00,
  "total": 384.98
}
```

**Evaluation**: Field accuracy + calculation validation
**Analytical score**: ⭐⭐⭐⭐⭐ (very deterministic, math checks)
**Creative score**: ⭐ (minimal judgment, format is constrained)

---

### Option 4: Form Field Extraction

**Input**: Mixed text (job application, survey response, etc.)
**Output**: Specific fields extracted with validation

**Example**:
```
Input: "My name is Jane Doe, I live at 123 Main St, Boston MA 02101.
Email: jane@example.com, Phone: 617-555-1234"

Output:
{
  "name": "Jane Doe",
  "address": "123 Main St, Boston MA 02101",
  "email": "jane@example.com",
  "phone": "617-555-1234"
}
```

**Evaluation**: Field extraction accuracy + format validation
**Analytical score**: ⭐⭐⭐⭐ (clear formats, validation rules)
**Creative score**: ⭐⭐ (parsing variations, name formatting)

---

### Option 5: Multi-Document Information Synthesis

**Input**: Multiple related documents
**Output**: Consolidated structured data

**Example**:
```
Input: 3 news articles about the same event

Output:
{
  "event": "Product Launch",
  "date": "2024-10-15",
  "key_facts": [...],
  "sources": [...],
  "conflicting_information": [...]
}
```

**Evaluation**: Completeness + accuracy + conflict resolution
**Analytical score**: ⭐⭐ (complex synthesis)
**Creative score**: ⭐⭐⭐⭐ (judgment on conflicts, relevance, summary)

---

## 🎯 Evaluation Approaches

### Approach A: Exact Match (Most Analytical)

- Provide test dataset with ground truth JSON
- Score: % exact matches on all fields
- **Pros**: Objective, deterministic, easy to automate
- **Cons**: Doesn't capture "close enough" (e.g., "John Smith" vs "Smith, John")

### Approach B: Field-Level Accuracy (Balanced)

- Score each field independently
- Allow format variations (dates, names)
- Calculate precision/recall per field type
- **Pros**: More forgiving, realistic
- **Cons**: Need to define equivalence rules

### Approach C: Olympic Judging (Most Creative)

- Use 3 LLM judges (like 1.608 poetry experiments)
- Rate extraction quality, completeness, formatting
- **Pros**: Handles subjective quality, edge cases
- **Cons**: Less objective, slower

### Approach D: Hybrid (Analytical + Quality)

- Baseline: Exact match accuracy (60 points)
- Quality: Error handling, edge cases (20 points)
- Code quality: Tests, architecture (20 points)
- **Pros**: Balances objectivity with real-world quality
- **Cons**: More complex evaluation

---

## 🔬 Hypothesis Framework

### Hypothesis A: Extraction is Analytical
**Prediction**: Method 4 (Adaptive TDD) wins
**Why**: Clear right/wrong answers favor TDD approach
**Pattern**: Similar to validators (1.5XX series) where M4 won
**Confidence**: Medium

### Hypothesis B: Extraction is Creative
**Prediction**: Method 2 (Specification-Driven) wins
**Why**: LLM prompting quality dominates, judgment calls matter
**Pattern**: Extends LLM Creative pattern (N=4→N=5)
**Confidence**: Medium-High (based on 100% LLM task consistency so far)

### Hypothesis C: Hybrid/Task-Dependent
**Prediction**: Winner varies by extraction type
**Why**: Invoice parsing (analytical) ≠ NER (creative)
**Pattern**: New discovery - LLM tasks exist on spectrum
**Confidence**: Low (would require multiple sub-experiments)

---

## 💡 Design Recommendations

### Recommendation 1: Start Simple (Invoice Parsing)
**Why**:
- Most analytical (deterministic, clear right answers)
- Easy to evaluate (exact match possible)
- High practical value (common use case)
- Best test of "analytical LLM" hypothesis
- If M2 wins here, analytical category probably doesn't exist!

**Tasks**: Parse 10-20 invoice variations
- Different formats (formal invoice, receipt, estimate)
- Edge cases (missing fields, formatting variations)
- Validation (totals match, dates valid)

**Evaluation**: Field-level accuracy (60%) + code quality (40%)

---

### Recommendation 2: Medium Complexity (JSON Extraction)
**Why**:
- Balanced analytical/creative
- Flexible (can test multiple domains)
- Moderate practical value
- Tests judgment vs rules

**Tasks**: Extract structured JSON from:
- News articles (person, org, date, location)
- Product descriptions (name, price, features, specs)
- Job postings (title, salary, location, requirements)

**Evaluation**: Field accuracy + format handling

---

### Recommendation 3: Comprehensive Suite (All Types)
**Why**:
- Maps full spectrum (analytical → creative)
- Discovers task-dependent patterns
- Highest research value
- Most time-consuming (4-6 hours vs 2-3)

**Tasks**: All 5 types above
**Evaluation**: Mixed (exact match for invoice, judging for synthesis)

---

## 🎓 What We'll Learn

### If Method 4 Wins:
✅ "Analytical LLM" category exists (NEW PATTERN!)
✅ Clear right/wrong answers → TDD advantage
✅ Validators pattern extends to LLM extraction
✅ spawn-solutions guidance: Use M4 for extraction, M2 for creative

### If Method 2 Wins:
✅ ALL LLM tasks are creative (pattern expansion)
✅ Prompt engineering always dominates
✅ LLM Creative pattern → VERY STRONG (N=5)
✅ spawn-solutions guidance: Always use M2 for LLM tasks

### If Results are Mixed:
✅ LLM tasks exist on spectrum
✅ Task characteristics determine methodology
✅ New taxonomy needed (beyond creative/analytical)
✅ spawn-solutions guidance: Context-dependent

---

## ❓ Decision Points for You

Before proceeding, decide:

1. **Scope**: Single task type (invoice) or multiple (comprehensive)?
   - Single = 2-3 hours, clearer hypothesis test
   - Multiple = 4-6 hours, maps spectrum

2. **Evaluation**: Exact match, field accuracy, hybrid, or olympic judging?
   - Exact match = most analytical
   - Olympic judging = most like existing LLM experiments

3. **Test data**: How many examples per method?
   - 10-20 = quick validation
   - 50-100 = statistical confidence
   - Real vs synthetic data?

4. **Primary research goal**:
   - Prove/disprove analytical LLM category? → Invoice parsing + exact match
   - Map full spectrum? → Comprehensive suite + mixed evaluation
   - Practical tool? → JSON extraction + field accuracy

---

## 📝 Next Steps

Once you decide on the above:

1. I'll write TASK_SPECIFICATION.md with:
   - Exact input/output examples
   - Test dataset specification
   - API requirements
   - Success criteria

2. I'll write PREDICTIONS.md with:
   - Expected winner per hypothesis
   - Score predictions per method
   - Code size estimates
   - Development time estimates

3. I'll write EXECUTION_PLAN.md with:
   - 4-method parallel execution steps
   - Evaluation checklist
   - Timeline

4. You'll review and approve before execution

---

## 🤔 My Recommendation

**Go with Invoice Parsing (Recommendation 1)**

**Why**:
- Cleanest test of analytical hypothesis
- Most deterministic task type (math validation possible)
- High practical value (invoices everywhere)
- 2-3 hour time commitment
- If M2 wins here, analytical category very unlikely to exist elsewhere
- If M4 wins, we've discovered new pattern!

**Evaluation**: Hybrid approach
- 60 points: Field extraction accuracy (exact match on key fields)
- 20 points: Error handling (invalid totals, missing fields, edge cases)
- 20 points: Code quality (tests, architecture, maintainability)

**Test dataset**: 15-20 invoice variations
- 10 standard invoices (training baseline)
- 5 edge cases (missing fields, format variations)
- 5 error cases (invalid totals, bad dates)

**What do you think?** Ready to go with invoice parsing, or want to explore another option?
