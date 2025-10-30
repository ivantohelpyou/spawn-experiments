# Experiment X.XXX: [Title]

**Series**: [Series Name]
**Date**: [Date]
**Pattern Under Test**: [Pattern Name]
**Builds On**: [Previous Experiment or N/A]

---

## 🎯 Experiment Objective

[Describe the research question and what this experiment aims to validate]

**Research Question**: [Specific question this experiment answers]

---

## 📋 Task Requirements

### Context

[Describe the starting point, what already exists, and what needs to be built]

### Functional Requirements

[List all functional requirements the implementation must satisfy]

1. **Requirement 1**: [Description]
2. **Requirement 2**: [Description]
3. **Requirement 3**: [Description]

### Technical Requirements

[List technical constraints and tools to use]

- **Language**: [Programming language]
- **Framework**: [Framework/library requirements]
- **Database**: [Database type if applicable]
- **Python Version**: [Version requirement]

### Quality Requirements

[List quality standards for code, tests, and documentation]

1. **Code Quality**: [Standards for clean, maintainable code]
2. **Testing**: [Test coverage and quality requirements]
3. **Documentation**: [Documentation requirements]

---

## 📊 Deliverables

Each method produces:

### Required Files

1. **Source Code**:
   - [List specific files needed, e.g., `models.py`, `api.py`]

2. **Tests**:
   - `test_[name].py` - [Description of test coverage]

3. **Configuration**:
   - [List config files, e.g., `requirements.txt`, `alembic.ini`]

4. **Documentation**:
   - `README.md` - [What should be in the README]
   - `[OPTIONAL_PLAN].md` - [Additional documentation if needed]

---

## ✅ COMPLETION CHECKLIST (REQUIRED)

**Before marking your implementation complete, you MUST verify ALL of the following:**

### File Preservation (CRITICAL)

- [ ] All source code files committed to git
- [ ] All test files committed to git
- [ ] All configuration files committed to git (requirements.txt, config files, etc.)
- [ ] All documentation files committed to git (README.md, PLAN.md, etc.)
- [ ] Files are in correct `method-N/` directory (not method-1 if you're working on method-2!)
- [ ] `git status` shows clean working tree or committed changes
- [ ] No uncommitted files remain in working directory

### Verification Commands

Run these commands before reporting complete:

```bash
# 1. Verify you're in the correct directory
pwd
# Expected: /home/ivanadamin/spawn-experiments/experiments/X.XXX/method-N/

# 2. Check git status
git status
# Expected: "nothing to commit, working tree clean" OR staged changes ready

# 3. If uncommitted files exist, commit them
git add experiments/X.XXX/method-N/
git commit -m "Complete: [description of what you built]"

# 4. Verify files are in git
git ls-tree -r HEAD experiments/X.XXX/method-N/

# 5. Count files (should be at least 3: code, tests, docs)
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep -v ".pyc" | grep -v "__pycache__" | wc -l
# Expected: >= 3 files minimum, typically 5-10 files

# 6. Verify file types exist
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep "\.py$"  # Source code
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep "test_"  # Tests
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep "README" # Docs
```

### Completion Criteria

✅ **You MAY mark complete if**:
- All verification commands succeed
- File count >= 3 (minimum: code + tests + docs)
- All three file types present (code, tests, docs)
- Git shows files in correct method-N/ directory

❌ **You MUST NOT mark complete if**:
- Any verification command fails
- File count < 3
- Files missing any category (code, tests, or docs)
- Files exist on disk but not in git
- Files committed to wrong method directory

### Consequences

**⚠️ CRITICAL**: If files are not committed to git when you mark complete, your implementation **CANNOT BE EVALUATED** and will receive a score of **0/100**.

Files that exist only on disk but not in git effectively do not exist for evaluation purposes.

---

## 🔬 Hypothesis

**Predicted Winner**: [Method name and predicted score]

**Rationale**:
[Explain why you predict this method will win]

**Predicted Scores**:
- Method 1 (Immediate): [Score]/100
- Method 2 (Specification-Driven): [Score]/100
- Method 3 (TDD): [Score]/100
- Method 4 (Adaptive TDD): [Score]/100

**Reasoning**:
[Explain the reasoning behind each prediction]

---

## 🎯 Validation Criteria

### Test Cases

[Describe specific test cases that must pass]

```python
def test_example():
    """Example test that validates core functionality."""
    # Test implementation
    pass
```

---

## 📝 Methodology-Specific Guidance

### Method 1 (Immediate)

**Approach**: Dive in and implement quickly

**Remember**:
- **COMMIT FREQUENTLY** - Don't lose work at the end
- Commit after each major file created
- Final commit with all deliverables before marking complete

### Method 2 (Specification-Driven)

**Approach**: Plan comprehensively, then implement

**Remember**:
- Commit your specification document first
- Then commit implementation files
- Ensure all deliverables preserved in git

### Method 3 (TDD)

**Approach**: Write tests first (RED), then implement (GREEN)

**Remember**:
- Commit test files first (RED phase)
- Commit implementation files after tests pass (GREEN phase)
- Both test and implementation files must be in git

### Method 4 (Adaptive TDD)

**Approach**: Test strategically (critical paths only)

**Remember**:
- Commit tests as you write them
- Commit implementation incrementally
- Don't over-invest in tests at expense of implementation
- **Deliver working solution first**, perfect tests second

---

## 🏁 Completion

**Status**: Ready for parallel execution across all 4 methodologies

**Next Steps**:
1. Execute all 4 methods simultaneously
2. **Verify deliverables committed to git** (CRITICAL)
3. Measure results
4. Analyze patterns

**Connection**: [How this experiment fits into the broader research pattern]

---

## 📚 References

- [Link to related experiments]
- [Link to pattern documentation]
- [Link to previous similar experiments]

---

**Template Version**: 2.0 (with deliverable preservation requirements)
**Last Updated**: October 29, 2025
**Changes**: Added COMPLETION CHECKLIST section to prevent file loss incidents
