# Skill: next-experiment

Analyze NEXT_EXPERIMENTS_CHECKLIST.md and recommend the next experiment to run.

## Usage

```
/next-experiment
```

Or with filter:
```
/next-experiment --priority=high
/next-experiment --domain=llm
/next-experiment --status=ready
```

## What This Skill Does

Analyzes the experiment checklist and recommends what to run next based on:
- Research priorities
- Pattern confidence levels
- Dependency chains
- Strategic value
- Practical impact

## Instructions

When this skill is invoked:

1. **Read current state**:
   - Read `docs/NEXT_EXPERIMENTS_CHECKLIST.md`
   - Identify all incomplete experiments (unchecked `- [ ]`)
   - Read recent experiment reports to understand context

2. **Analyze patterns**:

   **Check confidence levels**:
   - Library wrappers: N=? (EXPLORATORY/PROVISIONAL/ROBUST/VERY STRONG?)
   - LLM integration: N=? confidence?
   - Simulation: N=? confidence?
   - Other domains: N=? confidence?

   **Identify thresholds**:
   - PROVISIONAL → ROBUST: Need N=4-6
   - ROBUST → VERY STRONG: Need N≥7 or N≥5 with 100% consistency
   - Pattern already VERY STRONG: Optional to continue

3. **Categorize uncompleted experiments**:

   **HIGH PRIORITY** - Critical gaps or low-hanging fruit:
   - Experiments that strengthen PROVISIONAL patterns to ROBUST
   - Experiments that complete series (e.g., 3/4 done in a domain)
   - High-impact practical applications
   - Dependency blockers (needed before other experiments)

   **MEDIUM PRIORITY** - Valuable but not urgent:
   - Experiments that strengthen ROBUST to VERY STRONG
   - Exploratory experiments in new domains
   - Nice-to-have validations

   **LOW PRIORITY** - Optional or future work:
   - Experiments validating already VERY STRONG patterns
   - Experiments with unclear ROI
   - Experiments blocked by missing dependencies

4. **Check dependencies**:
   - Does experiment require components from other experiments?
   - Are prerequisites complete (e.g., S1.127 research for 1.623)?
   - Are there synergies with recent experiments?

5. **Evaluate strategic value**:

   **Research value** (score 1-5):
   - Will this establish new pattern? (+5)
   - Will this strengthen existing pattern? (+3)
   - Will this validate edge case? (+2)
   - Will this replicate known result? (+1)

   **Practical value** (score 1-5):
   - Common spawn-solutions use case? (+5)
   - Unlocks new components? (+4)
   - Demonstrates capability? (+3)
   - Interesting but niche? (+2)
   - Academic only? (+1)

   **Execution ease** (score 1-5):
   - Simple, well-defined task? (+5)
   - Moderate complexity? (+3)
   - Complex or unclear? (+1)

6. **Create recommendation**:

   ```markdown
   # Next Experiment Recommendation

   ## 🎯 Recommended: {ID} - {Title}

   **Priority**: {HIGH/MEDIUM/LOW}
   **Estimated Time**: {time}
   **Domain**: {domain}

   ### Why This Experiment?

   1. **{Primary reason}**
      - {Evidence/context}

   2. **{Secondary reason}**
      - {Evidence/context}

   3. **{Tertiary reason}**
      - {Evidence/context}

   ### Current Pattern Status

   - **{Domain}**: {Current confidence} (N={n})
   - **After this experiment**: {New confidence} (N={n+1})
   - **Impact**: {What this unlocks/validates}

   ### Practical Outputs

   - {Component/tool that will be created}
   - {Use case it enables}
   - {Integration opportunity}

   ### Prerequisites

   ✓ {Prerequisite 1}
   ✓ {Prerequisite 2}
   [ ] {Missing prerequisite if any}

   ### Alternative Options

   If not this experiment, consider:

   **Option 2**: {ID} - {Title}
   - {Why this is good alternative}
   - {Trade-offs}

   **Option 3**: {ID} - {Title}
   - {Why this is good alternative}
   - {Trade-offs}

   ### Next Steps

   1. Review recommendation
   2. If approved: `/start-experiment {ID} "{description}"`
   3. Fill in TASK_SPECIFICATION.md
   4. Complete PREDICTIONS.md
   5. Run: `/run-experiment {ID}`

   ---

   **Confidence in recommendation**: {HIGH/MEDIUM/LOW}
   **Reasoning**: {Why this is the right choice now}
   ```

7. **Handle filters** (if provided):

   **--priority=high**: Only show HIGH PRIORITY experiments
   **--domain=llm**: Filter by domain (llm, library, simulation, cli, etc.)
   **--status=ready**: Only show experiments with all prerequisites met

   If filter provided, adjust recommendation accordingly.

8. **Special cases**:

   **If pattern is VERY STRONG**:
   ```
   Note: {Domain} pattern is already VERY STRONG (N={n}, {consistency}% consistency)

   Further experiments in this domain are OPTIONAL.

   Consider:
   - Moving to unexplored domains
   - Building practical applications using proven patterns
   - Exploring edge cases if interesting
   ```

   **If multiple equally good options**:
   ```
   Multiple strong candidates found:

   1. {ID} - {Title} (Research value: {score}/10)
   2. {ID} - {Title} (Research value: {score}/10)
   3. {ID} - {Title} (Research value: {score}/10)

   Recommendation: Start with #{1} because {reason}

   But {2} or {3} are also excellent choices if you prefer {alternative benefit}
   ```

   **If no clear next experiment**:
   ```
   All high-priority experiments complete! 🎉

   Options:
   1. Strengthen existing patterns (continue N→N+1)
   2. Explore new domains (EXPLORATORY experiments)
   3. Build practical applications (spawn-solutions integration)
   4. Write up research findings (publication/presentation)

   Current status:
   - Library wrappers: {status}
   - LLM integration: {status}
   - Simulation: {status}
   - Validation: {status}
   ```

## Scoring Algorithm

**Total Score** = (Research Value × 2) + (Practical Value × 1.5) + (Execution Ease × 0.5)

Higher score = better next experiment

**Tie-breaker**:
1. Higher research value wins
2. If still tied, higher practical value wins
3. If still tied, easier execution wins

## Example Output

```
# Next Experiment Recommendation

## 🎯 Recommended: 1.613 - Text Summarization (LLM Domain Boundary)

**Priority**: HIGH
**Estimated Time**: 2 hours
**Domain**: LLM Integration

### Why This Experiment?

1. **Maps LLM creative vs analytical boundary**
   - Library wrappers are PROVEN (N=5, VERY STRONG)
   - LLM integration has creative pattern (poetry: Method 2 wins)
   - Gap: Is summarization creative or analytical?

2. **High practical value for spawn-solutions**
   - Document summarization common use case
   - Code review summaries
   - Research paper abstracts

3. **Strategic series starter (1/4 in LLM taxonomy)**
   - Would begin 4-experiment series (1.613-1.616)
   - Establishes LLM task classification framework
   - Clear pattern mapping opportunity

### Current Pattern Status

- **LLM Creative Tasks**: PROVISIONAL (N=3 poetry experiments)
- **LLM Analytical Tasks**: No data yet
- **After this experiment**: Begin analytical mapping (N=1)
- **Impact**: First data point for analytical LLM tasks

### Practical Outputs

- Working text summarization tool
- LLM prompt templates for summarization
- Evaluation metrics for summary quality
- Component for spawn-solutions documentation tools

### Prerequisites

✓ Ollama installed and running
✓ LLM models available (llama3.2, etc.)
✓ Methodology framework V4 ready
✓ Olympic judging system from 1.608 series

### Alternative Options

**Option 2**: 1.620 - Cash Flow NPV Calculator
- Practical financial tool using 1.623 numpy-financial
- Immediate spawn-solutions value
- Deterministic (easier to validate)

**Option 3**: 1.624 - QuantLib Wrapper
- Tests extreme complexity boundary
- OPTIONAL (library pattern already VERY STRONG at N=5)
- High complexity, niche use case

### Next Steps

1. Review recommendation
2. If approved: `/start-experiment 1.613 "text-summarization"`
3. Fill in TASK_SPECIFICATION.md (summarization API)
4. Complete PREDICTIONS.md (creative vs analytical hypothesis)
5. Run: `/run-experiment 1.613`

---

**Confidence in recommendation**: HIGH
**Reasoning**: Library wrappers are complete (VERY STRONG), LLM boundary mapping is high-value unexplored territory, and summarization is practical use case.
```

## Important Notes

- Always check pattern confidence levels (N counts)
- Recommend completing series before jumping domains
- Prioritize HIGH research value + HIGH practical value
- Consider execution ease as tie-breaker only
- Update recommendation based on latest experiment results
- Don't recommend experiments with missing prerequisites
- Flag OPTIONAL experiments clearly (pattern already strong)

## Integration with Other Skills

Works well with:
- `/start-experiment` - To initialize recommended experiment
- `/update-experiment-index` - After completing recommended experiment
- Use this skill at start of research session to prioritize work
