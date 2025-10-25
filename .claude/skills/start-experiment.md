# Skill: start-experiment

Initialize a new spawn-experiments experiment with complete documentation structure.

## Usage

```
/start-experiment <experiment-id> <short-description>
```

**Example**: `/start-experiment 1.625 prophet-advanced-features`

## What This Skill Does

Creates complete experiment structure following spawn-experiments V4 framework:

1. **Creates directory structure**:
   ```
   experiments/<experiment-id>/
   ├── README.md
   ├── TASK_SPECIFICATION.md
   ├── PREDICTIONS.md
   ├── EXECUTION_PLAN.md
   ├── method-1/
   ├── method-2/
   ├── method-3/
   └── method-4/
   ```

2. **Generates documentation templates**:
   - README.md with experiment overview
   - TASK_SPECIFICATION.md with API requirements
   - PREDICTIONS.md with pre-experiment predictions (V4 framework)
   - EXECUTION_PLAN.md with methodology execution steps

3. **Prompts for key details**:
   - Library/domain to test
   - Research question
   - Expected pattern (ROBUST, PROVISIONAL, etc.)
   - Connection to spawn-solutions (if any)

## Instructions

When this skill is invoked:

1. **Parse arguments**:
   - Extract experiment ID (e.g., "1.625")
   - Extract short description (e.g., "prophet-advanced-features")

2. **Gather context**:
   Ask the user:
   - What library/domain are you testing?
   - What's the research question?
   - Is this continuing a pattern (ROBUST, PROVISIONAL)?
   - Any connection to spawn-solutions research?
   - Expected winner (if known)?

3. **Create directory structure**:
   ```bash
   mkdir -p experiments/<id>/{method-1,method-2,method-3,method-4}
   ```

4. **Generate README.md**:
   - Title: "Experiment {id}: {description}"
   - Date: Current date
   - Status: In Progress
   - Framework: V4 (with Predictions)
   - Research question
   - Context from previous experiments
   - Hypothesis section
   - Experiment design (4 methods)
   - Evaluation rubric (100 points)
   - Timeline estimate
   - Connection to spawn-solutions (if applicable)

5. **Generate TASK_SPECIFICATION.md**:
   - Library/API to wrap
   - Core functionality requirements
   - API specification with examples
   - Implementation requirements
   - Test data examples
   - Success criteria
   - Expected quality scores per method

6. **Generate PREDICTIONS.md**:
   - Meta-prediction framework
   - Primary predictions (winner, scores)
   - Methodology rankings prediction
   - Detailed predictions per method
   - Code size predictions
   - Development time predictions
   - Confidence levels
   - Post-experiment validation checklist

7. **Generate EXECUTION_PLAN.md**:
   - Pre-execution checklist
   - Phase 1: Method 1 (manual)
   - Phase 2: Method 2 (Task agent)
   - Phase 3: Method 3 (Task agent)
   - Phase 4: Method 4 (Task agent)
   - Phase 5: Evaluation
   - Phase 6: Reporting
   - Timeline summary

8. **Create placeholder .gitkeep files** in method directories

9. **Output summary**:
   - List all files created
   - Next steps (fill in TASK_SPECIFICATION details)
   - Reminder to complete PREDICTIONS before execution

## Template Variables

Use these patterns from existing experiments as templates:
- For library wrappers: See 1.610, 1.611, 1.612, 1.623
- For LLM integration: See 1.608, 1.608.A, 1.608.B
- For validators: See 1.501-1.506
- For simulation: See 1.700-1.703

## Example Output

```
✓ Created experiments/1.625-prophet-advanced-features/
✓ Generated README.md (experiment overview)
✓ Generated TASK_SPECIFICATION.md (API requirements)
✓ Generated PREDICTIONS.md (V4 framework predictions)
✓ Generated EXECUTION_PLAN.md (methodology execution steps)
✓ Created method-{1,2,3,4}/ directories

Next steps:
1. Fill in TASK_SPECIFICATION.md details (API functions, examples)
2. Complete PREDICTIONS.md (make predictions BEFORE execution)
3. Review EXECUTION_PLAN.md
4. Run: /run-experiment 1.625 (when ready)

Reminder: Complete PREDICTIONS.md BEFORE any implementation!
```

## Notes

- ALWAYS create PREDICTIONS.md (V4 framework requirement)
- Use existing experiments as templates for consistency
- Ensure experiment ID follows numbering convention
- Mark predictions section as "MUST COMPLETE BEFORE EXECUTION"
