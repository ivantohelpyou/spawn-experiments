# Skill: update-experiment-index

Update experiment documentation after completing an experiment.

## Usage

```
/update-experiment-index <experiment-id>
```

**Example**: `/update-experiment-index 1.625`

## What This Skill Does

Updates all relevant documentation files after experiment completion:
- `docs/EXPERIMENT_INDEX.md` - Add experiment entry
- `docs/NEXT_EXPERIMENTS_CHECKLIST.md` - Mark complete, update status
- `findings/README.md` - Add new findings (if any)
- Main `README.md` - Update if major finding

## Prerequisites

- Experiment must be complete
- EXPERIMENT_REPORT.md must exist
- Scores and findings must be finalized

## Instructions

When this skill is invoked:

1. **Read experiment report**:
   - Read `experiments/{id}/EXPERIMENT_REPORT.md`
   - Extract key information:
     - Winner and scores
     - Development times
     - Key findings
     - Pattern validation results
     - Confidence level updates

2. **Update docs/EXPERIMENT_INDEX.md**:

   Find the appropriate section based on experiment numbering:
   - 1.1XX: String Processing
   - 1.2XX: Mathematical Operations
   - 1.3XX: Data Structures
   - 1.4XX: Security/Cryptography
   - 1.5XX: Input Validation
   - 1.6XX: LLM Integration
   - 1.7XX: Simulation
   - 2.XXX: CLI Tools
   - 3.XXX: Applications

   Add entry:
   ```markdown
   #### [1.XXX - Title](../experiments/{id}/EXPERIMENT_REPORT.md)
   *{Date} | {Domain}*
   - **Problem**: {description}
   - **Winner**: Method {X} ({score}/100)
   - **Key Finding**: {finding}
   - **Pattern**: {ROBUST confirmed, etc.}
   - **Status**: ✅ Completed
   ```

3. **Update docs/NEXT_EXPERIMENTS_CHECKLIST.md**:

   Find the experiment in the checklist and update:
   ```markdown
   - [x] **{id} - {title}** ✅ COMPLETE
     - **Result**: Method {X} won - {score}/100
     - **Pattern**: {confirmation/deviation}
     - **Achievement**: {e.g., ROBUST confidence reached}
     ```

   Update status summaries:
   - Increment completion counts
   - Update confidence levels (e.g., N=4 → N=5)
   - Update pattern status (PROVISIONAL → ROBUST)

4. **Update findings/README.md** (if new finding created):

   If experiment established new finding:
   ```markdown
   ### Finding #{number}: {title}
   **Status**: {Confidence Level} (N={n})
   **From**: Experiments {list}
   **Domain**: {domain}

   {One-line summary}

   [Read Full Finding](../findings/{number}-{slug}.md)
   ```

   Update totals:
   - Total Findings: {n} → {n+1}
   - {Confidence Level} Findings: {x} → {x+1}

5. **Update main README.md** (if major finding):

   If this is a major finding (ROBUST+, significant impact):

   Add to "🏆 Major Research Findings" section:
   ```markdown
   ### {Number}. **{Title}** ⭐ NEW
   {Summary paragraph}
   - Key evidence
   - Practical implication
   - **[Full Analysis](findings/{number}-{slug}.md)**
   ```

   Update "📊 Research Portfolio":
   - Increment "Completed Experiments" count
   - Update domain counts
   - Add to "Validated Findings" if new finding

6. **Check for special updates**:

   **If library wrapper experiment**:
   - Update library wrapper series count (N=4 → N=5)
   - Update confidence level tracking
   - Update UNLOCKED_COMPONENTS_MAP.md if component ready

   **If LLM integration experiment**:
   - Update LLM methodology leaderboard
   - Update poetry generator series (if applicable)

   **If simulation experiment**:
   - Update simulation + optimization confidence
   - Update UNLOCKED_COMPONENTS_MAP.md

7. **Create git commit** (optional):
   ```bash
   git add docs/EXPERIMENT_INDEX.md docs/NEXT_EXPERIMENTS_CHECKLIST.md findings/README.md README.md
   git commit -m "Docs: Update for experiment {id} completion"
   ```

8. **Output summary**:
   ```
   ✓ Updated docs/EXPERIMENT_INDEX.md
   ✓ Updated docs/NEXT_EXPERIMENTS_CHECKLIST.md
   [✓ Updated findings/README.md]
   [✓ Updated README.md (major finding)]

   Experiment {id} documentation complete!

   Changes:
   - Added experiment entry to index
   - Marked {id} complete in checklist
   - Updated pattern status: {old} → {new}
   [- Added Finding #{number}]

   Next: Review changes and commit
   ```

## Update Patterns

### For continuing a series:
```markdown
**{Series} Series**: N={n} → N={n+1}
- Confidence: {old} → {new}
- Pattern: {description}
```

### For completing a pattern:
```markdown
**Achievement**: {Pattern} confidence reached (N={n})
- Expected pattern: ✅ CONFIRMED
- All {n}/{n} experiments consistent
```

### For major milestone:
```markdown
**MILESTONE**: {description}
- {achievement}
- Unlocks: {what this enables}
```

## Important Notes

- Always update EXPERIMENT_INDEX.md
- Always update NEXT_EXPERIMENTS_CHECKLIST.md
- Only update README.md for major findings (ROBUST+, significant impact)
- Maintain consistent formatting across all updates
- Use existing entries as templates
- Update confidence levels accurately (N counts, percentages)
- Link everything properly (relative paths)

## Cross-Reference Checklist

After updating, verify:
- [ ] Experiment ID is consistent across all files
- [ ] Links work (test relative paths)
- [ ] Confidence levels match (N={n} everywhere)
- [ ] Pattern status is consistent
- [ ] No broken markdown formatting
- [ ] Dates are correct
