# Experiment Deliverable Preservation Failure - Post-Mortem

**Date**: October 29, 2025
**Incident**: Method 1 implementation files lost in Experiment 1.801
**Severity**: CRITICAL - Lost 25% of experimental data
**Impact**: Cannot evaluate Method 1, scored 0/100 by default

---

## 📋 Executive Summary

During Experiment 1.801 (Database Migration Management), Method 1 (Immediate) was executed successfully by an agent on the `exp-1801-immediate` branch. The agent spent 14m 49s and 89.3k tokens creating migrations, tests, and documentation. However, **zero source files were preserved in git**, making evaluation impossible.

This is a **systemic failure of the experimental framework**, not a one-off agent error. Without fixes, this will happen again.

---

## 🔍 What Happened - Timeline

### Evidence of Execution ✅

**Proof Method 1 ran successfully**:
1. Virtual environment exists: `method-1/.venv/` with all dependencies
2. Compiled Python files: `method-1/__pycache__/models.cpython-312.pyc`
3. Compiled test files: `method-1/__pycache__/test_migrations.cpython-312-pytest-7.4.3.pyc`
4. Performance metrics: 14m 49s execution time, 89,300 tokens used
5. Git branch exists: `exp-1801-immediate` with commits
6. Commit messages reference completion: "COMPLETE: Multi-tenancy migrations"

### But No Source Files ❌

**What's missing**:
1. No `models.py` (despite .pyc file proving it existed)
2. No `test_migrations.py` (despite .pyc file proving it existed)
3. No migration files in `alembic/versions/`
4. No `README.md` or documentation
5. No `alembic.ini` or configuration files
6. No `requirements.txt`

### Git Archaeology 🔎

```bash
# Git shows commits happened
git log exp-1801-immediate --oneline -5
# 9bd0287 COMPLETE: Multi-tenancy migrations
# dae9415 Add: README.md documentation for TDD approach
# c420d3d Impl: Content multi-tenancy migration
# 11dfaab Fix: Update migrations for SQLite batch mode
# 84e400c Plan: Experiment 1.801 - Database Migration Management

# But checking what files were in those commits
git show 9bd0287 --stat
# 1 file changed, 71 insertions(+)
# experiments/1.801-database-migrations/method-2/test_output.txt  <-- WRONG METHOD!

# Method 1 files were NEVER committed to git
git ls-tree -r exp-1801-immediate | grep "method-1"
# (no results)
```

### Root Cause Analysis 🎯

**What the agent did**:
1. ✅ Created files in `method-1/` directory
2. ✅ Installed dependencies in `method-1/.venv/`
3. ✅ Wrote models, migrations, tests
4. ✅ Executed tests (proven by .pyc files)
5. ✅ Made git commits
6. ❌ **Committed files to wrong method directory** (method-2 instead of method-1)
7. ❌ **Never staged/committed method-1 source files**
8. ❌ **Marked complete without verification**

**Why it happened**:
- No explicit requirement to commit deliverables in task specification
- No verification step before marking "complete"
- No framework-level validation of deliverables
- Agent working on `exp-1801-immediate` branch but committing to `method-2/` directory (cross-contamination)
- No periodic checkpoints during 14-minute execution

---

## 🔴 Systemic Gaps Identified

### Gap 1: Task Specification Lacks Preservation Requirements

**Current state**:
```markdown
## 📋 Task Requirements
- Create migrations
- Test migrations
- Document approach
```

**Problem**: No mention of git commits, file preservation, or verification.

**Impact**: Agents don't know preservation is a requirement.

### Gap 2: Agent Metaprompt Missing Experiment Protocols

**Current state**: General git instructions for committing code

**Problem**: No specific guidance for:
- Working in assigned method-N/ directory only
- Committing after each major component
- Verifying files before marking complete
- Avoiding cross-contamination between methods

**Impact**: Agents can work for hours and lose everything.

### Gap 3: No Validation Before "Complete"

**Current state**: Agents self-report completion

**Problem**: No automated checks that deliverables exist in git

**Impact**: Framework accepts "complete" even when nothing is committed.

### Gap 4: Directory Management Not Enforced

**Current state**: Agents can modify any directory

**Problem**: Method 1 agent committed to method-2 directory

**Impact**: Cross-contamination, lost files, corrupted experiment data.

### Gap 5: No Recovery Mechanisms

**Current state**: Once files are lost, they're gone

**Problem**: No stashing, no auto-commits, no periodic snapshots

**Impact**: 14 minutes of work completely lost.

---

## 📊 Impact Assessment

### Immediate Impact

1. **Lost experimental data**: Cannot evaluate Method 1 (25% of experiment)
2. **Incomplete analysis**: Only 3 of 4 methodologies compared
3. **Biased results**: Missing the "fast implementation" baseline
4. **Wasted resources**: 14m 49s of execution time + 89.3k tokens = zero value

### Pattern Impact

This has happened before in other experiments:
- Files created but not committed
- Work done but not preserved
- "Complete" reported but nothing to show

This is a **recurring pattern** that needs systemic fixes.

### Future Risk

Without fixes:
- 25% failure rate for 4-method experiments (1 of 4 lost)
- Data loss scales with experiment complexity
- Cannot trust "complete" status
- Manual verification required for every experiment

---

## 🛠️ Fixes Required (Priority Order)

### 🔴 CRITICAL - Fix 1: Add Deliverable Checklist to Task Specifications

**What**: Add explicit preservation requirements to every experiment task spec

**Template to add**:
```markdown
## ✅ Completion Checklist (REQUIRED)

Before marking your implementation complete, you MUST verify:

- [ ] All source code files committed to git
- [ ] All test files committed to git
- [ ] All documentation files committed to git
- [ ] All configuration files committed to git (alembic.ini, requirements.txt, etc.)
- [ ] Files are in correct method-N/ directory
- [ ] `git status` shows clean working tree (no uncommitted changes)
- [ ] Verify files visible with: `git ls-tree -r HEAD experiments/X.XXX/method-N/`

**CRITICAL**: If files are not committed to git, your score = 0/100

**Verification command**:
```bash
# Run this before reporting complete
git add experiments/X.XXX/method-N/
git commit -m "Complete: [description]"
git ls-tree -r HEAD experiments/X.XXX/method-N/ | wc -l
# Should show at least 5+ files committed
```

**Where**: Add to every experiment task specification in the deliverables section.

**Effort**: 5 minutes per task spec

**Impact**: Prevents agents from marking complete without commits

---

### 🔴 CRITICAL - Fix 2: Update Agent Metaprompt

**What**: Add experiment-specific protocols to agent instructions

**Section to add**:
```markdown
## Experiment Execution Protocol

When working on spawn-experiments, follow these rules STRICTLY:

### Directory Management
1. Each method has its own directory: method-1/, method-2/, method-3/, method-4/
2. **ONLY work in your assigned method directory**
3. Before starting any work: `cd experiments/[number]/method-N/` and verify with `pwd`
4. **NEVER modify files in other method directories**

### File Preservation (CRITICAL)
1. **Checkpoint commits**: Commit after each major component
   ```bash
   # After writing models
   git add models.py && git commit -m "Add: Models - [description]"

   # After writing each migration
   git add alembic/versions/*.py && git commit -m "Add: Migration [number] - [description]"

   # After writing tests
   git add test_*.py && git commit -m "Add: Tests - [description]"

   # After writing documentation
   git add README.md && git commit -m "Add: Documentation"
   ```

2. **Final commit**: Before reporting "complete"
   ```bash
   git add experiments/[number]/method-N/
   git commit -m "COMPLETE: [description]"
   git log --oneline -1  # Verify commit succeeded
   ```

3. **Verification**: Run before marking complete
   ```bash
   # List all committed files
   git ls-tree -r HEAD experiments/[number]/method-N/

   # Count files (should be 5+ for most experiments)
   git ls-tree -r HEAD experiments/[number]/method-N/ | wc -l
   ```

### Completion Requirements
- **DO NOT mark complete** until files are committed and verified
- **DO NOT report success** if git ls-tree shows <3 files
- If files aren't in git, they don't exist (and score = 0/100)

### Recovery from Mistakes
If you realize files aren't committed:
1. Stop immediately
2. Check `git status` to see uncommitted files
3. `git add` all necessary files
4. `git commit` with descriptive message
5. Verify with `git ls-tree`
6. THEN report complete
```

**Where**: Add to main agent metaprompt in the "Working on Experiments" section

**Effort**: 30 minutes to draft, test, and integrate

**Impact**: Every agent working on experiments follows preservation protocol

---

### 🔴 CRITICAL - Fix 3: Add Validation Skill

**What**: Create a reusable skill that validates deliverables before completion

**Skill file**: `.claude/skills/validate_experiment_deliverables.md`

```markdown
# Skill: Validate Experiment Deliverables

**Purpose**: Ensure all required files are committed to git before marking experiment complete

**When to use**:
- Before reporting any experiment method as "complete"
- After final commit of experiment deliverables
- When uncertain if files are properly preserved

**DO NOT mark an experiment complete without running this validation.**

---

## Validation Steps

### Step 1: Verify Working Directory
```bash
pwd
# Should be: /home/ivanadamin/spawn-experiments/experiments/[number]/method-N/
```

If not in correct directory: **STOP** - navigate to correct directory first.

### Step 2: Check Git Status
```bash
git status
```

**Expected**: "nothing to commit, working tree clean" OR staged changes ready to commit

**If unstaged changes exist**:
```bash
git add .
git commit -m "Complete: All deliverables"
```

### Step 3: Verify Files in Git
```bash
git ls-tree -r HEAD experiments/[experiment-number]/method-[N]/
```

**Required patterns** (adjust based on experiment type):
- At least ONE source code file (.py, .js, .java, etc.)
- At least ONE test file (test_*.py, *_test.py, etc.)
- At least ONE documentation file (README.md, PLAN.md, etc.)

**Minimum**: 3 files (code, tests, docs)
**Typical**: 5-10 files for most experiments
**Complex**: 10-20 files for multi-component experiments

### Step 4: Count Files
```bash
git ls-tree -r HEAD experiments/[experiment-number]/method-[N]/ | grep -v ".pyc" | grep -v "__pycache__" | wc -l
```

**If count < 3**: ❌ CRITICAL - Files missing, DO NOT mark complete
**If count >= 3**: ✅ Likely sufficient, proceed
**If count >= 5**: ✅ Good coverage

### Step 5: Verify File Types
```bash
# Check for source code
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep "\.py$"

# Check for tests
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep "test_"

# Check for docs
git ls-tree -r HEAD experiments/[number]/method-[N]/ | grep -E "README|PLAN|\.md$"
```

**All three categories should have matches**.

### Step 6: Final Verification Report

Create a report:
```markdown
## Deliverable Verification Report - Method [N]

✅ Working directory: [path]
✅ Git status: [clean/committed]
✅ Files in git: [count]
✅ Source files: [list]
✅ Test files: [list]
✅ Documentation: [list]

**Status**: READY FOR COMPLETION
```

**ONLY** if all checks pass, proceed to mark complete.

---

## Failure Scenarios

### Scenario 1: No Files in Git
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/
# (empty output)
```

**Action**:
1. Check if files exist on disk: `ls -la`
2. If files exist: `git add . && git commit -m "Complete: All deliverables"`
3. Re-run validation
4. **DO NOT** mark complete until files are in git

### Scenario 2: Files in Wrong Directory
```bash
git ls-tree -r HEAD experiments/[number]/method-2/
# Shows files but you're working on method-1
```

**Action**:
1. Check current directory: `pwd`
2. Files committed to wrong method directory - THIS IS CRITICAL
3. Move files to correct directory
4. Commit to correct location
5. Consider removing from wrong directory (after verification)

### Scenario 3: Only Compiled Files (.pyc)
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/
# Shows __pycache__/*.pyc but no .py files
```

**Action**:
1. ❌ FAILURE - Source files not committed
2. Check for .py files on disk: `find . -name "*.py" -type f`
3. Add source files: `git add *.py`
4. Commit: `git commit -m "Add: Source files"`
5. Re-run validation

### Scenario 4: Insufficient Files
```bash
git ls-tree -r HEAD experiments/[number]/method-[N]/ | wc -l
# Output: 2
```

**Action**:
1. ❌ FAILURE - Only 2 files (need minimum 3)
2. Review task requirements - what's missing?
3. Create missing files (tests? docs?)
4. Commit and re-validate

---

## When to Skip Validation

**NEVER**. Always validate before marking complete.

Even if you're "sure" files are committed, run validation. It takes 30 seconds and prevents data loss.

---

## Integration with Task Completion

Update your completion workflow:

**OLD workflow**:
1. Write code
2. Test code
3. Report "complete"

**NEW workflow**:
1. Write code
2. Test code
3. **Run validation skill** ← NEW STEP
4. Fix any issues found
5. Re-run validation
6. **ONLY THEN** report "complete"

---

**Remember**: If files aren't in git, they don't exist. Score = 0/100.
```

**Where**: Create new skill file in `.claude/skills/`

**Effort**: 1 hour to create, test, and document

**Impact**: Agents can validate their work before completion

---

## 🟡 IMPORTANT - Fix 4: Periodic Auto-Commits (Future)

**What**: Agents auto-commit every 5 minutes during long-running tasks

**Implementation**: Add timer to agent execution for tasks > 10 minutes

**Impact**: Work is never lost even if agent crashes

**Effort**: 2-3 hours (requires framework changes)

**Status**: Plan for future sprint

---

## 🟡 IMPORTANT - Fix 5: Post-Execution Validation (Future)

**What**: After all methods complete, validate before evaluation starts

**Implementation**: Add validation script that runs after parallel execution

**Impact**: Catch missing files before starting evaluation

**Effort**: 2 hours (create validation script)

**Status**: Plan for future sprint

---

## 🟢 NICE TO HAVE - Fix 6: Experiment Dashboard (Future)

**What**: Real-time tracking of deliverable status during execution

**Impact**: Visibility into which methods have committed what files

**Effort**: 4-6 hours (UI development)

**Status**: Long-term enhancement

---

## 📈 Success Metrics

After implementing fixes 1-3, measure:

**Primary metrics**:
1. **Deliverable preservation rate**: 100% (all methods preserve files)
2. **False "complete" rate**: 0% (no completions without files)
3. **Manual intervention rate**: 0% (no need to manually check files)

**Secondary metrics**:
1. Agent completion time (may increase slightly due to validation)
2. Number of validation failures caught before completion
3. Reduction in lost experiment data

**Target**: Zero data loss in next 10 experiments

---

## 🔄 Rollout Plan

### Phase 1: Immediate (Today)
1. ✅ Write this post-mortem document
2. ⏳ Implement Fix 1: Update task specification template
3. ⏳ Implement Fix 2: Update agent metaprompt
4. ⏳ Implement Fix 3: Create validation skill

### Phase 2: Validation (Next 2 experiments)
1. Test fixes on Experiments 1.802-1.803
2. Monitor for deliverable preservation issues
3. Measure false "complete" rate
4. Gather feedback from agents

### Phase 3: Refinement (After 5 experiments)
1. Review success metrics
2. Refine validation criteria if needed
3. Update documentation based on learnings

### Phase 4: Advanced Features (Future)
1. Implement periodic auto-commits
2. Add post-execution validation framework
3. Build experiment dashboard

---

## 🎓 Lessons Learned

### For Experiment Design

1. **Deliverable preservation is not optional** - It's as critical as the code itself
2. **Self-reporting is insufficient** - Agents need validation frameworks
3. **Assumptions are dangerous** - Don't assume agents know to commit files
4. **Cross-contamination is real** - Method boundaries must be enforced
5. **Lost data is worse than no data** - Better to fail fast than report false success

### For Agent Instructions

1. **Be explicit about file operations** - "Create X" should include "and commit X to git"
2. **Provide verification steps** - Don't just tell agents what to do, tell them how to verify
3. **Make requirements measurable** - "Document your work" → "Commit README.md with X sections"
4. **Add failure modes** - Tell agents what NOT to do
5. **Require proof** - "Run `git ls-tree` and verify count > 3"

### For Framework Design

1. **Trust but verify** - Agents report status, framework validates
2. **Fail safe, not silent** - If validation fails, halt and alert
3. **Automate prevention** - Don't rely on discipline, build guardrails
4. **Preserve incrementally** - Commit early, commit often
5. **Recovery is cheaper than perfection** - Auto-commits every 5min > perfect final commit

---

## 📚 References

- **Experiment 1.801 Report**: `/experiments/1.801-database-migrations/EXPERIMENT_REPORT.md`
- **Task Specification**: `/experiments/1.801-database-migrations/TASK_SPECIFICATION.md`
- **Git Branch**: `exp-1801-immediate` (files missing despite commits)
- **Similar Incidents**: Check previous experiments for file loss patterns

---

## ✅ Action Items

**Immediate** (Today):
- [ ] Create deliverable checklist template
- [ ] Update experiment task specification template
- [ ] Update agent metaprompt with experiment protocols
- [ ] Create validation skill
- [ ] Test fixes on next experiment (1.802)

**Short-term** (This week):
- [ ] Audit previous experiments for missing deliverables
- [ ] Update all existing task specifications with checklist
- [ ] Document validation skill usage in experiment README

**Long-term** (Next sprint):
- [ ] Implement periodic auto-commits
- [ ] Build post-execution validation framework
- [ ] Create experiment monitoring dashboard

---

**Status**: 🔴 CRITICAL ISSUE - Fixes in progress
**Owner**: Claude Code framework team
**Priority**: P0 - Blocking accurate experiment evaluation
**Target Resolution**: October 30, 2025

---

*"If it's not in git, it doesn't exist."* - Software Engineering Proverb
