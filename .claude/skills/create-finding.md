# Skill: create-finding

Document a validated research finding in the findings/ directory.

## Usage

```
/create-finding <finding-number> "<title>"
```

**Example**: `/create-finding 14 "Strategic Testing Superiority in Library Wrappers"`

## What This Skill Does

Creates a comprehensive, evidence-based finding document in `findings/` directory following spawn-experiments validation standards.

## Prerequisites

- Finding must be validated (not just hypothesis)
- Must have evidence from ≥1 experiment
- Preferably has statistical confidence (PROVISIONAL, ROBUST, VERY STRONG)

## Instructions

When this skill is invoked:

1. **Parse arguments**:
   - Extract finding number (e.g., "14")
   - Extract title (e.g., "Strategic Testing Superiority")

2. **Gather context**:
   Ask user:
   - Which experiment(s) provide evidence?
   - What's the confidence level? (EXPLORATORY, PROVISIONAL, ROBUST, VERY STRONG)
   - What's the core finding in one sentence?
   - What are the practical implications?
   - Any counter-evidence or limitations?

3. **Read supporting experiments**:
   - Read EXPERIMENT_REPORT.md from cited experiments
   - Extract relevant data, scores, metrics
   - Note sample size (N=X)

4. **Create finding document** at `findings/{number}-{slug}.md`:

   **Structure**:
   ```markdown
   # Finding #{number}: {title}

   **Status**: {Confidence Level} (N={sample size})
   **Date**: {current date}
   **Experiments**: {list of experiment IDs}
   **Domain**: {e.g., Library Wrappers, LLM Integration, etc.}

   ---

   ## Summary

   [One-paragraph summary of the finding]

   ---

   ## Evidence

   ### Experiment {ID}: {title}
   - **Result**: [key result]
   - **Data**: [supporting data]
   - **Significance**: [why this matters]

   [Repeat for each experiment]

   ### Statistical Summary

   | Metric | N | Mean | Range | Std Dev |
   |--------|---|------|-------|---------|
   | [metric] | [n] | [mean] | [min-max] | [σ] |

   ---

   ## Mechanism

   **Why does this happen?**

   [Explanation of the underlying mechanism]

   **Contributing factors**:
   1. [Factor 1]
   2. [Factor 2]

   ---

   ## Confidence Assessment

   **Confidence Level**: {EXPLORATORY/PROVISIONAL/ROBUST/VERY STRONG}

   **Basis**:
   - Sample size: N={n}
   - Consistency: {X}/{Y} experiments confirm ({%})
   - Effect size: {large/medium/small}
   - Alternative explanations ruled out: {Yes/Partial/No}

   **Confidence Criteria**:
   - EXPLORATORY: N=1, initial observation
   - PROVISIONAL: N=2-3, pattern emerging
   - ROBUST: N=4-6, consistent pattern
   - VERY STRONG: N≥7 OR N≥5 with 100% consistency

   **Current Status**: {justification for confidence level}

   ---

   ## Practical Implications

   ### For Developers
   - [Actionable recommendation 1]
   - [Actionable recommendation 2]

   ### For AI Researchers
   - [Research implication 1]
   - [Research implication 2]

   ### For Product Teams
   - [Product implication 1]
   - [Product implication 2]

   ---

   ## Limitations

   **Known limitations**:
   - [Limitation 1]
   - [Limitation 2]

   **Boundary conditions**:
   - [When this finding applies]
   - [When it might not apply]

   **Counter-evidence**: {None identified / [describe if exists]}

   ---

   ## Related Findings

   - [Finding #X]: {relationship}
   - [Finding #Y]: {relationship}

   ---

   ## Future Research

   **Open questions**:
   1. [Question 1]
   2. [Question 2]

   **Suggested experiments**:
   - [Experiment idea 1]
   - [Experiment idea 2]

   ---

   ## References

   - [Experiment {ID}](../experiments/{id}/EXPERIMENT_REPORT.md)
   - [Related finding](../findings/{number}-{slug}.md)

   ---

   **Last Updated**: {date}
   **Status**: Active research / Validated / Superseded
   ```

5. **Update findings/README.md**:
   - Add entry to findings index
   - Update total count
   - Add to appropriate category
   - Update confidence summary

6. **Suggest related updates**:
   - Should this update any experiment checklists?
   - Should this update methodology recommendations?
   - Should this create a new finding tag?

7. **Output summary**:
   ```
   ✓ Created findings/{number}-{slug}.md
   ✓ Updated findings/README.md

   Finding #{number}: {title}
   - Confidence: {level} (N={n})
   - Evidence: {experiment list}
   - Status: Active research

   Next steps:
   1. Review finding document
   2. Consider updating:
      - docs/NEXT_EXPERIMENTS_CHECKLIST.md
      - META_PROMPT_GENERATOR_V4.md (if methodology finding)
      - README.md (if major finding)
   3. Commit with: git commit -m "Finding #{number}: {title}"
   ```

## Confidence Level Guidelines

### EXPLORATORY (N=1)
- Initial observation from single experiment
- Interesting but needs validation
- High uncertainty

### PROVISIONAL (N=2-3)
- Pattern emerging across 2-3 experiments
- Moderate confidence
- Some consistency observed

### ROBUST (N=4-6)
- Strong pattern across 4-6 experiments
- High confidence
- Consistent results

### VERY STRONG (N≥7 or N≥5 with 100% consistency)
- Very high confidence
- Well-established pattern
- Production-ready guidance

## Examples

**Example 1**: Library Wrapper Pattern (VERY STRONG, N=5)
- 5 experiments, Method 4 wins all 5
- 100% consistency
- Scores range: 92-98/100

**Example 2**: LLM Integration Advantage (ROBUST, N=4)
- 4 experiments, Method 2 wins 3/4
- 75% consistency
- Effect size: 10-18 point advantage

## Important Notes

- Only create findings for validated patterns (not hypotheses)
- Document limitations honestly
- Update confidence as more experiments run
- Link to all supporting experiments
- Make practical implications actionable
