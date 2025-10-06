# Experiment 1.609: Intent Classifier

**Status**: 🔬 Ready to Execute
**Type**: Dual Purpose - New Feature + Finding #09 Validation
**Series**: 1.6XX Ollama Integration

---

## Quick Summary

Build an intent classification function while testing whether prompt engineering principles from creative tasks (haiku) generalize to analytical tasks (classification).

**Design**: 2 prompt levels × 4 methodologies = **8 implementations**

**Time**: 5-8 hours total

---

## Two Goals

### 1. Build Intent Classifier (Primary)
Create a working function that classifies user queries into intent categories:
```python
classify_intent("What's the weather?", ["weather", "news", "search"])
# → IntentResult(intent="weather", confidence=0.95)
```

### 2. Validate Finding #09 Domain Generalization (Secondary)
**Test**: Do haiku prompt principles improve classification tasks?
- **Level A**: Baseline minimal prompts
- **Level B**: Optimized prompts (haiku principles applied)

**If Level B is better** → Finding #09 validates as universal
**If no difference** → Finding #09 is creative-task specific

---

## Why This Design Is Better Than 1.608.C

### ✅ Fixes Applied

1. **Tests actual prompt quality** (LLM prompts in code, not task specs)
2. **Tests domain generalization** (creative → analytical)
3. **More efficient** (8 implementations vs 16)
4. **Clearer signal** (2 meaningful levels vs 4 gradual levels)
5. **Produces useful tool** (intent classifier for chatbots/CLIs)

### ✅ Resolves Open Questions

- **Variable isolation**: Testing Variable B (LLM prompts), not Variable A (task specs)
- **Domain specificity**: Directly tests if haiku principles generalize
- **Method 2 confound**: All implementations get same task, Method 2 does its thing

---

## Prompt Levels

### Level A: Baseline (Minimal)
```
Classify this query: {query}
Intents: {intents}
Return the intent.
```

### Level B: Optimized (Haiku Principles)
```
Clear structure + Multiple diverse examples + Meta-structure
+ Quality criteria + Error handling
(Full template in EXPERIMENT_SETUP.md)
```

---

## Test Dataset

**20 test queries** across 5 domains:
- Weather queries (4)
- Task management (4)
- Calendar/time (4)
- Search/information (4)
- Ambiguous/edge cases (4)

**3 intent taxonomies**:
- Personal assistant
- Smart home
- E-commerce

---

## Expected Outcomes

### Scenario A: Finding #09 Validates ✅
Level B implementations show:
- 20-35% faster development
- +3 to +7 quality points
- Better classification accuracy
- Effect across all methodologies

**Result**: Finding #09 → ✅ VALIDATED (universal)

### Scenario B: Finding #09 Domain-Specific ⚠️
Level B shows no improvement or mixed results

**Result**: Finding #09 → Creative task specific

### Scenario C: New Discovery ✨
Unexpected patterns emerge (methodology interactions, analytical-specific principles)

---

## Deliverables

- [ ] 8 complete implementations
- [ ] Validation report for Finding #09
- [ ] Intent classifier comparison
- [ ] Working CLI demo (best implementation)
- [ ] Updated Finding #09 (validated/refined)

---

## Files

- **[EXPERIMENT_SETUP.md](EXPERIMENT_SETUP.md)** - Complete design (READ THIS)
- **EXPERIMENT_1609_REPORT.md** - Results (after execution)

---

## Prerequisites

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Start service
ollama serve &

# Pull model
ollama pull llama3.2  # 2GB
```

---

## Timeline

- **Preparation**: 30 min (prompt templates, test dataset)
- **Execution**: 1.5-2.5 hours (8 parallel implementations)
- **Evaluation**: 2-3 hours (code quality, accuracy testing)
- **Analysis**: 1-2 hours (Finding #09 validation)

**Total**: 5-8 hours (can be split)

---

## Success Criteria

**Minimum**: All 8 implementations work, clear Level A vs B comparison
**Good**: Finding #09 validates OR refines with clear evidence
**Excellent**: New discoveries about prompt engineering patterns

---

## Related

- [1.608 - Story-to-Haiku](../1.608-story-to-haiku/) (where Finding #09 discovered)
- [1.608.C - ON HOLD](../1.608.C-progressive-prompt-enhancement/) (design issues, this replaces it)
- [Finding #09](../../findings/09-prompt-engineering-force-multiplier-1608.md) (what we're validating)
- [OLLAMA_EXPERIMENTS_SERIES.md](../../docs/OLLAMA_EXPERIMENTS_SERIES.md) (1.6XX series overview)

---

**Ready to execute when you are!**
