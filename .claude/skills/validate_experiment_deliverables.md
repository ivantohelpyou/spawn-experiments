# Skill: Validate Experiment Deliverables

**Purpose**: Ensure all required files are committed to git before marking experiment complete

**When to use**:
- Before reporting any experiment method as "complete"
- After final commit of experiment deliverables
- When uncertain if files are properly preserved
- As part of the completion workflow

**DO NOT mark an experiment complete without running this validation.**

---

## ⚡ Quick Start

Run this validation before marking any experiment complete:

```bash
# Navigate to your method directory
cd experiments/[number]/method-[N]/

# Run validation commands
pwd                                                               # Step 1
git status                                                        # Step 2
git ls-tree -r HEAD experiments/[number]/method-[N]/              # Step 3
git ls-tree -r HEAD experiments/[number]/method-[N]/ | wc -l     # Step 4
```

If all commands succeed and file count >= 3, you can mark complete.

---

## 📋 Detailed Validation Steps

### Step 1: Verify Working Directory

**Command**:
```bash
pwd
```

**Expected output**:
```
/home/ivanadamin/spawn-experiments/experiments/[number]/method-[N]
```

**Validation**:
- ✅ Path ends with your assigned `method-[N]/` directory
- ❌ Path ends with different method number → Wrong directory!
- ❌ Path doesn't include experiments/ → Wrong location!

**If validation fails**:
```bash
# Navigate to correct directory
cd /home/ivanadamin/spawn-experiments/experiments/[number]/method-[N]/
pwd  # Verify again
```

---

### Step 2: Check Git Status

**Command**:
```bash
git status
```

**Expected output (one of)**:
```
nothing to commit, working tree clean
```
OR
```
Changes to be committed:
  new file: [your files]
```

**Validation**:
- ✅ "nothing to commit, working tree clean" → All files committed
- ✅ "Changes to be committed" → Staged, ready to commit
- ⚠️ "Changes not staged for commit" → Files need to be added
- ⚠️ "Untracked files" → New files need to be added

**If unstaged or untracked files exist**:
```bash
# Stage all files in your method directory
git add experiments/[number]/method-[N]/

# Commit with descriptive message
git commit -m "Complete: Method [N] - [brief description]"

# Verify again
git status
```

---

### Step 3: Verify Files in Git

**Command**:
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/
```

**Expected output**:
```
100644 blob abc123... experiments/X.XXX/method-N/models.py
100644 blob def456... experiments/X.XXX/method-N/test_models.py
100644 blob ghi789... experiments/X.XXX/method-N/README.md
...
```

**Validation**:
- ✅ Shows multiple files → Files are committed
- ❌ Empty output → NO FILES IN GIT (critical failure!)
- ⚠️ Shows files but wrong directory → Files in wrong method-N/

**If no output or wrong directory**:
```bash
# Check if files exist on disk
ls -la

# If files exist but not in git
git add experiments/[number]/method-[N]/
git commit -m "Add: All deliverables"

# If files are in wrong directory
# Move them to correct directory first, then commit
```

---

### Step 4: Count Files

**Command**:
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep -v ".pyc" | grep -v "__pycache__" | wc -l
```

**Expected output**:
```
[number >= 3]
```

**Validation**:
- ✅ Count >= 5 → Good coverage (typical)
- ✅ Count >= 3 → Minimum acceptable (code + tests + docs)
- ⚠️ Count = 2 → Missing component (likely missing tests or docs)
- ❌ Count = 1 → Insufficient deliverables
- ❌ Count = 0 → NO FILES IN GIT (critical failure!)

**Minimum requirements by experiment type**:

| Experiment Type | Minimum Files | Typical Files |
|----------------|---------------|---------------|
| Simple Implementation | 3 (code, test, README) | 5-7 |
| With Migrations | 5 (code, test, README, config, migration) | 8-12 |
| Multi-Component | 7 (multiple code files, tests, docs) | 10-15 |

**If count is insufficient**:
- Review task specification for missing requirements
- Check for missing test files
- Check for missing documentation
- Create missing files and commit

---

### Step 5: Verify File Types

**Commands**:
```bash
# Check for source code files
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep "\.py$"

# Check for test files
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep "test_"

# Check for documentation
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep -E "README|\.md$"
```

**Expected**: All three commands should return at least one match

**Validation table**:

| File Type | Pattern | Required? | If Missing |
|-----------|---------|-----------|------------|
| Source Code | `*.py` (or language) | ✅ YES | Create implementation files |
| Tests | `test_*.py` | ✅ YES | Create test files |
| Documentation | `README.md` | ✅ YES | Create README |
| Configuration | `requirements.txt`, `*.ini` | ⚠️ Often | Check task spec |
| Migration Files | `alembic/versions/*.py` | ⚠️ Sometimes | Check if migrations required |

**If any required category is missing**:
- Source code missing → Create implementation
- Tests missing → Write test suite
- Documentation missing → Write README with usage instructions

---

### Step 6: Final Verification Report

Create a summary of your validation:

```markdown
## Deliverable Verification Report - Method [N]

**Experiment**: [number] - [name]
**Method**: [N] ([methodology name])
**Date**: [current date]

### Verification Results

✅ Working directory: /home/ivanadamin/spawn-experiments/experiments/[number]/method-[N]/
✅ Git status: clean / committed
✅ Files in git: [count] files

### Files Committed

**Source Code**:
- [file1.py]
- [file2.py]

**Tests**:
- [test_file1.py]
- [test_file2.py]

**Documentation**:
- [README.md]
- [PLAN.md] (if applicable)

**Configuration**:
- [requirements.txt]
- [config files]

### Status

✅ **PASSED** - All verification checks successful
✅ **READY FOR COMPLETION** - Safe to mark experiment complete

---

Verified by: [Your agent name]
Verification time: [timestamp]
```

**ONLY** mark experiment complete if status is PASSED.

---

## 🚨 Failure Scenarios & Recovery

### Scenario 1: No Files in Git

**Symptoms**:
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/
# (empty output - no files listed)
```

**Diagnosis**: Files created but never committed to git

**Recovery**:
```bash
# 1. Verify files exist on disk
ls -la
# Should show your files

# 2. Add all files to git
git add experiments/[number]/method-[N]/

# 3. Commit with descriptive message
git commit -m "Complete: Method [N] deliverables

Includes:
- Source code files
- Test suite
- Documentation
- Configuration

Status: Ready for evaluation"

# 4. Re-run validation
git ls-tree -r HEAD experiments/[number]/method-[N]/
# Should now show files
```

---

### Scenario 2: Files in Wrong Directory

**Symptoms**:
```bash
pwd
# Shows: .../method-2/

git ls-tree -r HEAD experiments/[number]/method-1/
# Shows files, but you're working on method-2!
```

**Diagnosis**: Files committed to wrong method-N/ directory

**Recovery**:
```bash
# Option A: If files only in wrong directory
# 1. Copy files to correct directory
cp -r experiments/[number]/method-1/* experiments/[number]/method-2/

# 2. Commit to correct location
cd experiments/[number]/method-2/
git add .
git commit -m "Fix: Add files to correct method directory"

# Option B: If files in both directories
# Just verify the correct directory has all needed files
git ls-tree -r HEAD experiments/[number]/method-2/
```

---

### Scenario 3: Only Compiled Files (.pyc)

**Symptoms**:
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/
# Shows: __pycache__/models.cpython-312.pyc
# But no .py source files
```

**Diagnosis**: Only compiled Python bytecode committed, not source

**Recovery**:
```bash
# 1. Check for .py source files on disk
find experiments/[number]/method-[N]/ -name "*.py" -type f

# 2. If source files exist, add them
git add experiments/[number]/method-[N]/*.py
git add experiments/[number]/method-[N]/test_*.py

# 3. Commit source files
git commit -m "Add: Source files (not just compiled bytecode)"

# 4. Re-run validation
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep "\.py$"
```

---

### Scenario 4: Insufficient File Count

**Symptoms**:
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/ | wc -l
# Output: 2 (need at least 3)
```

**Diagnosis**: Missing required file category (usually tests or docs)

**Recovery**:
```bash
# 1. Check what's missing
git ls-tree -r HEAD experiments/[number]/method-[N]/
# Example output shows: models.py, README.md
# Missing: test files!

# 2. Create missing files
# Create tests
cat > test_models.py << 'EOF'
"""Tests for models module."""
import pytest
from models import *

def test_example():
    """Example test."""
    assert True
EOF

# 3. Commit missing files
git add test_models.py
git commit -m "Add: Test suite"

# 4. Re-run validation
git ls-tree -r HEAD experiments/[number]/method-[N]/ | wc -l
# Should now be >= 3
```

---

### Scenario 5: Wrong Branch

**Symptoms**:
```bash
git branch --show-current
# Output: exp-1801-specification
# But you're assigned to Method 1 (should be exp-1801-immediate)
```

**Diagnosis**: Working on wrong git branch

**Recovery**:
```bash
# 1. Check if you have uncommitted work
git status

# 2. If uncommitted work exists, commit it first
git add experiments/[number]/method-[N]/
git commit -m "Work in progress: Method [N]"

# 3. Switch to correct branch
git checkout exp-[number]-[correct-method-name]

# 4. Verify you're now on correct branch
git branch --show-current
```

---

## ✅ When to Proceed with Completion

You MAY mark your experiment complete when:

1. ✅ All validation steps passed
2. ✅ File count >= 3 (minimum)
3. ✅ Source code files present
4. ✅ Test files present
5. ✅ Documentation files present
6. ✅ Files in correct method-[N]/ directory
7. ✅ Git status shows clean or committed
8. ✅ Task specification requirements met

**Create final report**:
```markdown
## Completion Report - Method [N]

I have completed Method [N] for Experiment [number].

**Verification Summary**:
- ✅ Files committed: [count] files
- ✅ Source code: [list files]
- ✅ Tests: [list files]
- ✅ Documentation: [list files]
- ✅ All validation checks passed

**Status**: COMPLETE and ready for evaluation

**Next steps**: Evaluate against scoring rubric
```

---

## ❌ When to HALT Completion

You MUST NOT mark experiment complete if:

1. ❌ Any validation step failed
2. ❌ File count < 3
3. ❌ Missing source code files
4. ❌ Missing test files
5. ❌ Missing documentation
6. ❌ Files exist on disk but not in git
7. ❌ Files in wrong method-[N]/ directory
8. ❌ Git status shows uncommitted changes

**Instead**:
- Fix the issues identified
- Commit missing files
- Re-run validation
- Only proceed when ALL checks pass

---

## 🔄 Integration with Workflow

### Standard Workflow (OLD)

```
1. Read task specification
2. Write code
3. Test code
4. Mark "complete" ← Missing verification!
```

### Updated Workflow (NEW)

```
1. Read task specification
2. Write code → commit after each file
3. Test code → commit tests
4. Run validation skill ← NEW STEP
5. Fix any issues found
6. Re-run validation
7. ONLY THEN mark "complete"
```

---

## 📊 Validation Checklist

Use this checklist for every experiment:

```
[ ] Step 1: Verified working directory with pwd
[ ] Step 2: Checked git status
[ ] Step 3: Listed files with git ls-tree
[ ] Step 4: Counted files (>= 3)
[ ] Step 5: Verified file types (source, tests, docs)
[ ] Step 6: Created verification report
[ ] All checks passed?
    [ ] Yes → Safe to mark complete
    [ ] No → Fix issues and re-validate
```

---

## 🎓 Remember

> **"If files are not in git, they don't exist."**

Your implementation will receive a score of **0/100** if files cannot be found in the git repository, even if you spent hours working on them.

**Always validate. Always commit. Always verify.**

---

## 📚 Additional Resources

- **Execution Guide**: `/docs/AGENT_EXPERIMENT_EXECUTION_GUIDE.md`
- **Task Template**: `/templates/EXPERIMENT_TASK_SPECIFICATION_TEMPLATE.md`
- **Post-Mortem**: `/notes/039-experiment-deliverable-preservation-failure.md`

---

**Skill Version**: 1.0
**Created**: October 29, 2025
**Purpose**: Prevent file loss in spawn-experiments
**Usage**: Run before marking any experiment complete
**Priority**: CRITICAL - Do not skip
