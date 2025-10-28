# Experiment 1.615: Data Extraction (Analytical LLM Hypothesis)

**Date**: 2025-10-27
**Status**: ✅ Ready to Execute
**Framework**: V4 (with Predictions)
**Domain**: LLM Integration

---

## 🎯 Research Question

**Do "analytical" LLM tasks exist, or are ALL LLM tasks inherently creative?**

### Context

- **LLM Creative Tasks**: ROBUST (N=4) - Method 2 wins 88-96/100
  - Poetry: Haiku (95/100), Iambic (88/100), Limerick (92/100)
  - Summarization: 96/100

- **Hypothesis**: Data extraction might be "analytical" (deterministic, right/wrong answers)
  - Test case: If M2 wins extraction tasks, analytical category likely doesn't exist
  - Test case: If M4 wins, we've discovered analytical LLM pattern!

---

## 📚 Planning Documents

**START HERE**: Read [EXPERIMENT_EXPLAINER.md](EXPERIMENT_EXPLAINER.md) first!

This explainer covers:
- 5 data extraction task types (invoice, NER, JSON, forms, synthesis)
- 4 evaluation approaches (exact match, field accuracy, olympic judging, hybrid)
- 3 hypothesis frameworks (analytical, creative, hybrid)
- Design recommendations
- What we'll learn from each outcome

**Then**: Review design decisions and proceed to TASK_SPECIFICATION.md

---

## 🎲 Predicted Outcomes

### Scenario A: Method 4 Wins (Analytical Pattern)
- ✅ "Analytical LLM" category exists (NEW!)
- ✅ Validator pattern extends to LLM extraction
- ✅ spawn-solutions: M4 for extraction, M2 for creative

### Scenario B: Method 2 Wins (Creative Pattern Expands)
- ✅ ALL LLM tasks are creative (N=4→N=5, VERY STRONG)
- ✅ Prompt engineering always dominates
- ✅ spawn-solutions: Always use M2 for LLM

### Scenario C: Mixed Results (Spectrum Exists)
- ✅ LLM tasks on spectrum (analytical ↔ creative)
- ✅ New taxonomy needed
- ✅ spawn-solutions: Context-dependent

---

## 📊 Experiment Design

**Task Type**: Multi-format data extraction (all three types - Option A)

**Three Extraction Types**:
1. Invoice/Receipt Parsing (most analytical)
2. JSON Field Extraction (balanced)
3. Named Entity Recognition (most creative)

**Evaluation**: Hybrid approach (45 pts accuracy + 25 pts code quality + 15 pts error handling + 15 pts tests)

**Test Dataset**: 30 test cases (10 per extraction type)

**Model**: llama3.2 (controlled - all methods use same model)

**Timeline**: 3-4 hours total

---

## 🚀 Next Steps

- [x] Read EXPERIMENT_EXPLAINER.md
- [x] Decide: Task scope (Option A - all three extraction types)
- [x] Decide: Evaluation approach (hybrid: accuracy + quality + tests)
- [x] Write TASK_SPECIFICATION.md (with 30 test cases)
- [x] Write PREDICTIONS.md (locked predictions)
- [x] Write EXECUTION_PLAN.md (4-method sequential execution)
- [ ] **Execute experiment** (follow EXECUTION_PLAN.md)
- [ ] Evaluate results
- [ ] Write EXPERIMENT_REPORT.md
- [ ] Update findings and checklist

---

## 🔗 Related Experiments

- **1.608-1.613**: LLM Creative pattern (N=4)
- **1.504**: Date validator (M4 wins analytical tasks)
- **1.610-1.612**: Library wrappers (M4 pattern)

---

## 📋 Planning Documents Complete

All planning documents are ready:

1. **[EXPERIMENT_EXPLAINER.md](EXPERIMENT_EXPLAINER.md)** - Design rationale and options
2. **[TASK_SPECIFICATION.md](TASK_SPECIFICATION.md)** - Complete spec with 30 test cases
3. **[PREDICTIONS.md](PREDICTIONS.md)** - Pre-execution predictions (LOCKED)
4. **[EXECUTION_PLAN.md](EXECUTION_PLAN.md)** - Step-by-step execution guide

**Ready to execute!** Follow EXECUTION_PLAN.md Phase 0 to begin.

---

**Status**: Planning complete, ready for execution (2025-10-27)
