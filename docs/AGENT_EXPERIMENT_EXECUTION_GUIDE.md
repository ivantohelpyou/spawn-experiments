# Agent Experiment Execution Guide

**Purpose**: Instructions for AI agents executing spawn-experiments
**Audience**: Claude Code agents working on methodology comparison experiments
**Priority**: CRITICAL - Follow these protocols to prevent data loss

---

## 🎯 Overview

When you're assigned to work on an experiment in the spawn-experiments repository, you're testing a specific development methodology (Immediate, Specification-Driven, TDD, or Adaptive TDD). Your work will be compared against other methodologies.

**Most Important Rule**: If your files aren't committed to git, your work doesn't exist and cannot be evaluated (score = 0/100).

---

## 📁 Directory Structure

Experiments follow this structure:

```
experiments/
└── X.XXX-experiment-name/
    ├── TASK_SPECIFICATION.md    # Your assignment (read this first!)
    ├── method-1/                 # Method 1 (Immediate) workspace
    ├── method-2/                 # Method 2 (Specification-Driven) workspace
    ├── method-3/                 # Method 3 (TDD) workspace
    └── method-4/                 # Method 4 (Adaptive TDD) workspace
```

**Critical Rule**: ONLY work in your assigned method-N/ directory. Never modify other method directories.

---

## 🔀 Branch Management

Each method works on its own git branch:

- **Method 1**: `exp-XXXX-immediate`
- **Method 2**: `exp-XXXX-specification`
- **Method 3**: `exp-XXXX-tdd`
- **Method 4**: `exp-XXXX-adaptive-tdd`

**Before starting work**:

```bash
# Verify you're on correct branch
git branch --show-current

# Verify you're in correct directory
pwd
# Should show: .../experiments/X.XXX-[name]/method-N/
```

---

## ✅ File Preservation Protocol (CRITICAL)

This is the #1 cause of experiment failure. Follow these steps EXACTLY.

### Step 1: Initial Setup

When starting work:

```bash
# Navigate to your assigned directory
cd experiments/X.XXX-[name]/method-N/

# Verify location
pwd

# Create initial commit (if needed)
git add .
git commit -m "Setup: Initial environment for Method N"
```

### Step 2: Checkpoint Commits

Commit after EACH major component:

```bash
# After writing models/core code
git add *.py
git commit -m "Add: [filename] - [brief description]"

# After writing migrations (if applicable)
git add alembic/versions/*.py
git commit -m "Add: Migration [number] - [what it does]"

# After writing tests
git add test_*.py
git commit -m "Add: Tests for [feature]"

# After writing documentation
git add README.md
git commit -m "Add: Documentation"

# After writing config files
git add requirements.txt alembic.ini *.ini *.yaml *.json
git commit -m "Add: Configuration files"
```

**Why checkpoint commits?**
- Prevents losing work if agent crashes
- Creates audit trail of development process
- Allows recovery from mistakes
- Proves files existed at each stage

### Step 3: Final Commit

Before marking work as complete:

```bash
# Stage ALL files in your method directory
git add experiments/X.XXX-[name]/method-N/

# Commit with descriptive message
git commit -m "COMPLETE: [Brief summary of what was built]

Deliverables:
- [File 1]: [Purpose]
- [File 2]: [Purpose]
- [File 3]: [Purpose]

Methodology: Method N ([Name])
Status: Ready for evaluation"

# Verify commit succeeded
git log --oneline -1
```

### Step 4: Verification (MANDATORY)

**DO NOT SKIP THIS STEP**. Run before marking complete:

```bash
# 1. Check git status
git status
# Expected: "nothing to commit, working tree clean"

# 2. List committed files
git ls-tree -r HEAD experiments/X.XXX-[name]/method-N/

# 3. Count files (exclude compiled files)
git ls-tree -r HEAD experiments/X.XXX-[name]/method-N/ | grep -v ".pyc" | grep -v "__pycache__" | wc -l
# Expected: >= 3 files minimum (code + tests + docs)

# 4. Verify file types present
git ls-tree -r HEAD experiments/X.XXX-[name]/method-N/ | grep "\.py$"    # Source
git ls-tree -r HEAD experiments/X.XXX-[name]/method-N/ | grep "test_"    # Tests
git ls-tree -r HEAD experiments/X.XXX-[name]/method-N/ | grep "README"   # Docs
```

**Verification must show**:
- ✅ At least 3 files committed
- ✅ Source code files present (.py, .js, .java, etc.)
- ✅ Test files present (test_*.py or *_test.py)
- ✅ Documentation present (README.md)

**If any check fails**: DO NOT mark complete. Fix issues first.

---

## 🚨 Common Mistakes to Avoid

### Mistake 1: Working in Wrong Directory ❌

```bash
# You're assigned to method-1 but currently in method-2
pwd
# Shows: .../method-2/  ← WRONG!

# Fix: Navigate to correct directory
cd ../method-1/
pwd  # Verify
```

**How to prevent**:
- Run `pwd` before starting any work
- Check that path ends with your assigned method-N/
- Set shell prompt to show current directory

### Mistake 2: Forgetting to Commit ❌

```bash
# You created files but didn't commit
ls -la
# Shows: models.py, test_models.py, README.md (all exist)

git ls-tree -r HEAD experiments/X.XXX/method-N/
# Shows: (empty) ← Files not in git!
```

**How to prevent**:
- Commit after each major file
- Run `git status` frequently
- Use verification commands before marking complete

### Mistake 3: Committing to Wrong Branch ❌

```bash
# You're on wrong branch
git branch --show-current
# Shows: exp-1801-specification (but you're Method 1!)

# Fix: Switch to correct branch
git checkout exp-1801-immediate
```

**How to prevent**:
- Verify branch before starting work
- Branch name should match your method number

### Mistake 4: Marking Complete Without Verification ❌

```bash
# You think you're done but haven't verified
# WRONG: Just reporting "complete"

# CORRECT: Run verification first
git ls-tree -r HEAD experiments/X.XXX/method-N/ | wc -l
# If output < 3: NOT DONE YET
```

**How to prevent**:
- Always run verification commands
- Never mark complete without verification
- Use the validation skill (see below)

### Mistake 5: Cross-Contamination ❌

```bash
# You accidentally modified files in method-2 while working on method-1
git status
# Shows:
#   modified: experiments/X.XXX/method-1/models.py  ← Correct
#   modified: experiments/X.XXX/method-2/README.md  ← WRONG!
```

**How to prevent**:
- Only work in your assigned directory
- Use `git status` before commits to catch mistakes
- Never `git add .` from root - be specific with paths

---

## 📝 Methodology-Specific Protocols

### Method 1: Immediate Implementation

**Your approach**: Dive in and code quickly

**File preservation strategy**:
```bash
# Fast iteration means FREQUENT commits
# Commit every 5-10 minutes or after each file

git add [file] && git commit -m "Quick commit: [what you just did]"
```

**Danger**: Speed can cause you to forget commits at the end

**Mitigation**: Set checkpoints
- After models: commit
- After first working version: commit
- After tests: commit
- Before marking complete: VERIFY

### Method 2: Specification-Driven

**Your approach**: Plan comprehensively, then implement

**File preservation strategy**:
```bash
# Phase 1: Commit specification
git add SPEC.md PLAN.md && git commit -m "Spec: Complete specification"

# Phase 2: Commit implementation
git add *.py && git commit -m "Impl: Implementation per specification"

# Phase 3: Commit tests
git add test_*.py && git commit -m "Test: Test suite per specification"
```

**Danger**: Creating detailed plans but forgetting to commit them

**Mitigation**: Commit spec FIRST, before writing any code

### Method 3: Test-Driven Development

**Your approach**: Tests first (RED), implementation second (GREEN)

**File preservation strategy**:
```bash
# RED phase: Commit failing tests
git add test_*.py && git commit -m "RED: Tests written (failing)"

# GREEN phase: Commit implementation
git add [implementation].py && git commit -m "GREEN: Implementation (tests passing)"

# REFACTOR phase: Commit improvements
git add [files] && git commit -m "REFACTOR: Improved [aspect]"
```

**Danger**: Committing implementation but forgetting test files

**Mitigation**: Commit tests FIRST. If tests aren't in git, it's not TDD.

### Method 4: Adaptive TDD

**Your approach**: Test strategically (critical paths only)

**File preservation strategy**:
```bash
# Commit tests for critical functionality
git add test_critical.py && git commit -m "Test: Critical path validation"

# Commit implementation incrementally
git add feature.py && git commit -m "Impl: Feature X"

# Commit simple features without tests
git add simple.py && git commit -m "Impl: Simple feature (no test needed)"
```

**Danger**: Over-investing in test infrastructure, under-delivering implementation

**Mitigation**:
- Deliver working solution FIRST
- Add comprehensive tests SECOND
- Commit both tests AND implementation
- **Balance is key**: Don't write 1,000 lines of tests for 26 lines of code

---

## 🔍 Using the Validation Skill

Before marking complete, use the validation skill:

```markdown
I need to validate my experiment deliverables before marking complete.

Please check:
- Experiment: X.XXX
- Method: N
- Directory: experiments/X.XXX-[name]/method-N/
```

The validation skill will:
1. Check your working directory
2. Verify git status
3. List committed files
4. Count files and verify minimum requirements
5. Check for required file types (code, tests, docs)
6. Provide a verification report

**Only mark complete if validation passes all checks.**

---

## 📋 Pre-Completion Checklist

Use this checklist every time before marking complete:

```
Working on: Experiment X.XXX, Method N

BEFORE marking complete, I have:

[ ] Verified I'm in correct directory (pwd shows method-N/)
[ ] Verified I'm on correct branch (matches my method number)
[ ] Created all required files:
    [ ] Source code files
    [ ] Test files
    [ ] Documentation files
    [ ] Configuration files
[ ] Committed all files to git (ran git add + git commit)
[ ] Verified git status shows clean or committed
[ ] Ran: git ls-tree -r HEAD experiments/X.XXX/method-N/
[ ] Verified file count >= 3
[ ] Verified source, test, and doc files all present
[ ] Run validation skill (if available)
[ ] Reviewed TASK_SPECIFICATION.md completion checklist

All checks passed? ✅ Safe to mark complete
Any check failed? ❌ Fix issues before marking complete
```

---

## 🆘 Recovery Procedures

### "I forgot to commit files"

```bash
# Check if files exist on disk
ls -la

# If files exist, commit them now
git add .
git commit -m "Complete: Adding missed files"

# Verify
git ls-tree -r HEAD experiments/X.XXX/method-N/ | wc -l
```

### "I committed to wrong directory"

```bash
# Files in method-2 but should be in method-1
git status
# Shows modifications in experiments/X.XXX/method-2/

# Option 1: Move files
mv experiments/X.XXX/method-2/[file] experiments/X.XXX/method-1/
git add experiments/X.XXX/method-1/[file]
git commit -m "Fix: Move file to correct method directory"

# Option 2: Recreate in correct location
cp experiments/X.XXX/method-2/[file] experiments/X.XXX/method-1/
cd experiments/X.XXX/method-1/
git add [file]
git commit -m "Add: [file] in correct directory"
```

### "I can't find my files"

```bash
# Check if files exist anywhere
find experiments/X.XXX/ -name "*.py" -type f

# Check if files were committed
git log --all --oneline -- experiments/X.XXX/method-N/

# Check if files are in different branch
git branch -a
git checkout [other-branch]
git ls-tree -r HEAD experiments/X.XXX/method-N/
```

### "I'm not sure what to commit"

Commit everything in your method directory:

```bash
cd experiments/X.XXX-[name]/method-N/
git add .
git commit -m "Complete: All deliverables for Method N"
```

---

## ⚡ Quick Reference Commands

```bash
# Where am I?
pwd

# What branch am I on?
git branch --show-current

# What files exist here?
ls -la

# What's uncommitted?
git status

# Commit everything in current directory
git add . && git commit -m "Description"

# What files are in git for my method?
git ls-tree -r HEAD experiments/X.XXX/method-N/

# How many files in git?
git ls-tree -r HEAD experiments/X.XXX/method-N/ | wc -l

# Show only Python files in git
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep "\.py$"

# Show only test files in git
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep "test_"

# Show only documentation in git
git ls-tree -r HEAD experiments/X.XXX/method-N/ | grep -E "README|\.md$"
```

---

## 🎯 Success Criteria

You have successfully completed your experiment when:

✅ All required files exist on disk
✅ All required files committed to git
✅ Files in correct method-N/ directory
✅ File count >= 3 (minimum)
✅ Source code files present
✅ Test files present
✅ Documentation present
✅ Git status clean or committed
✅ Verification commands all pass
✅ Task specification requirements met

**Only then** can you mark your work as complete.

---

## ⚠️ Final Warning

**If files are not in git, they don't exist.**

Your implementation will receive a score of **0/100** if deliverables cannot be found in the git repository, even if you spent hours working on them.

Always verify. Always commit. Always check.

---

## 📚 Additional Resources

- **Task Specification**: Read `TASK_SPECIFICATION.md` in experiment directory
- **Template**: See `/templates/EXPERIMENT_TASK_SPECIFICATION_TEMPLATE.md`
- **Validation Skill**: Use to verify before marking complete
- **Post-Mortem**: See `/notes/039-experiment-deliverable-preservation-failure.md` for what happens when you forget to commit

---

**Document Version**: 1.0
**Last Updated**: October 29, 2025
**Purpose**: Prevent file loss incidents in spawn-experiments
**Status**: ACTIVE - All agents must follow these protocols
