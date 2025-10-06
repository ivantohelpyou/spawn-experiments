# Experiment 1.608.C: Progressive Prompt Enhancement

**Status**: ⚠️ **ON HOLD - DESIGN ISSUES**
**Type**: Validation Study
**Validates**: [Finding #09 - Prompt Engineering as Force Multiplier](../../findings/09-prompt-engineering-force-multiplier-1608.md)

---

## ⚠️ WARNING: Critical Design Issues

**This experiment has unresolved questions. READ [EXPERIMENT_SETUP.md](EXPERIMENT_SETUP.md) before proceeding.**

**Key Issues**:
1. Conflates task specification quality vs LLM prompt quality
2. Domain specificity: haiku principles may not generalize
3. Method 2 confound: already does specification phase

**Recommendation**: Skip in favor of 1.609 Intent Classifier (tests domain generalization more efficiently)

---

## Quick Summary

Controlled validation study testing whether progressively enhanced prompts improve development speed and code quality across all four methodologies.

**Design**: 4 prompt levels × 4 methodologies = 16 parallel implementations

**Time**: 6-8 hours (can be split across sessions)

---

## What We're Testing

**Hypothesis**: Optimized prompts improve BOTH speed (22-36%) AND quality (+1 to +7 points) across all methodologies.

**From Finding #09**: Discovered in 1.608 Run 4 (exploratory pivot, needs controlled validation)

---

## The Prompt Levels

1. **Level 0 (Minimal)**: "Create a story-to-haiku converter"
2. **Level 1 (Structured)**: Requirements + technical details
3. **Level 2 (Enhanced)**: Level 1 + examples
4. **Level 3 (Optimized)**: Level 2 + diverse examples + meta-structure + quality criteria

---

## Expected Results

### If Finding #09 Validates:
- Clear improvement trend: Level 0 → Level 3
- Speed: 20-35% faster
- Quality: +5 to +7 points
- Universal benefit across all methodologies

### If It Doesn't:
- Context-dependent effects
- Methodology-specific benefits
- Alternative hypotheses to explore

---

## Files

- **[EXPERIMENT_SETUP.md](EXPERIMENT_SETUP.md)** - Complete experimental design (READ THIS FIRST)
- **EXPERIMENT_1608C_VALIDATION_REPORT.md** - Results (after execution)

---

## Related Experiments

- [1.608 - Story-to-Haiku Converter](../1.608-story-to-haiku/) (parent experiment)
- [Finding #09](../../findings/09-prompt-engineering-force-multiplier-1608.md) (what we're validating)
- [Finding #13](../../findings/13-wrapper-quality-affects-llm-output.md) (explains mechanism)
- [Finding #14](../../findings/14-example-bias-in-llm-prompts.md) (informs Level 3 design)

---

## Quick Start

1. Read [EXPERIMENT_SETUP.md](EXPERIMENT_SETUP.md) for full design
2. Ensure Ollama is running with required models:
   ```bash
   ollama pull llama3.2
   ollama pull phi3:mini
   ollama pull gemma2:2b
   ```
3. Execute using spawn-experiments framework
4. Analyze results and update Finding #09

---

**Next Experiment**: After validation, proceed to [1.609 - Intent Classifier](../../docs/OLLAMA_EXPERIMENTS_SERIES.md#1609---intent-classifier)
