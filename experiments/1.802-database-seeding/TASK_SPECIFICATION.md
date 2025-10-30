# Experiment 1.802: Database Seeding

**Series**: 1.8XX - Database Integrations (Viability Study)
**Date**: October 29, 2025
**Pattern Under Test**: Database-First Layered Architecture - Data Population (Layer 4)
**Builds On**: Experiments 1.800 (ORM Models) and 1.801 (Migrations)

---

## 🎯 Experiment Objective

Create database seeding scripts to populate initial data and generate test datasets, validating the ability to safely initialize databases with realistic data. This tests **data population capabilities** in the database-first architecture pattern.

**Research Question**: Which AI development methodology produces the highest quality database seeding scripts with proper data generation, consistency, and flexibility?

---

## 📋 Task Requirements

### Context

You are building on the validated multi-tenant blog system from experiments 1.800 and 1.801.

**Starting Point**:
- **Models**: Use Method 2's models from 1.800 (comprehensive, production-ready)
- **Migrations**: Use Method 3's migrations from 1.801 (test-driven, validated)
- **Database Schema**: Multi-tenant blog with Organizations, Users, Posts, Comments, Tags

**Your Task**: Create seeding scripts to populate this database with realistic data.

### Functional Requirements

Your seeding solution must support:

1. **Organization Seeding**
   - Create organizations with unique names and slugs
   - Support configurable number of organizations (1-100)
   - Generate realistic organization names

2. **User Seeding**
   - Create users belonging to organizations
   - Support configurable users per organization (1-50)
   - Generate realistic usernames, emails, names, bios
   - Respect unique constraints (username per org, global email)

3. **Content Seeding**
   - Create posts with realistic titles, content, slugs
   - Create comments on posts
   - Create tags and associate with posts
   - Support configurable ratios (e.g., 5 posts per user, 3 comments per post)

4. **Data Consistency**
   - All foreign keys valid
   - Multi-tenant isolation maintained (org_id consistency)
   - Timestamps realistic (created_at before updated_at)
   - No orphaned records

5. **Flexibility**
   - Support different data scales: small (10 orgs), medium (50 orgs), large (100 orgs)
   - Support different scenarios: empty, basic, rich (with comments/tags)
   - Support deterministic seeding (same seed = same data)

### Technical Requirements

- **Language**: Python 3.10+
- **ORM**: SQLAlchemy 2.0+ (use provided models)
- **Database**: SQLite (for testing)
- **Data Generation**: Use Faker library for realistic data
- **Seeding Strategy**: Idempotent (can run multiple times safely)

### Quality Requirements

1. **Code Quality**:
   - Clear separation of concerns (seeder classes, factory functions)
   - Type hints throughout
   - Comprehensive docstrings
   - Error handling for constraints

2. **Testing**:
   - Test seeding produces expected counts
   - Test data consistency (no broken FKs)
   - Test idempotency (run twice, still correct)
   - Test different scales/scenarios

3. **Documentation**:
   - README with usage examples
   - Document seeding strategies
   - Explain how to customize

---

## 📊 Deliverables

Each method produces:

### Required Files

1. **Source Code**:
   - `seed.py` - Main seeding script with CLI
   - `factories.py` - Data factory functions (generate users, posts, etc.)
   - `seeders.py` - Seeder classes for each model
   - `models.py` - Copy of standardized models (Method 2 from 1.800)
   - `requirements.txt` - Dependencies

2. **Tests**:
   - `test_seed.py` - Test seeding functionality
   - `test_factories.py` - Test factory functions
   - `test_idempotency.py` - Test running seed multiple times

3. **Configuration**:
   - `seed_config.yaml` or `seed_config.py` - Seeding configurations (small/medium/large)
   - Example configs for different scenarios

4. **Documentation**:
   - `README.md` - Usage guide with examples
   - `SEEDING_STRATEGY.md` - Explain approach (optional for Method 2)

---

## ✅ COMPLETION CHECKLIST (REQUIRED)

**Before marking your implementation complete, you MUST verify ALL of the following:**

### File Preservation (CRITICAL)

- [ ] All source code files committed to git (seed.py, factories.py, seeders.py, etc.)
- [ ] All test files committed to git (test_*.py)
- [ ] All configuration files committed to git (seed_config.*, requirements.txt)
- [ ] All documentation files committed to git (README.md, etc.)
- [ ] Models.py copied from standardized baseline and committed
- [ ] Files are in correct `method-N/` directory (not method-1 if you're working on method-2!)
- [ ] `git status` shows clean working tree or committed changes
- [ ] No uncommitted files remain in working directory

### Verification Commands

Run these commands before reporting complete:

```bash
# 1. Verify you're in the correct directory
pwd
# Expected: /home/ivanadamin/spawn-experiments/experiments/1.802-database-seeding/method-N/

# 2. Check git status
git status
# Expected: "nothing to commit, working tree clean" OR staged changes ready

# 3. If uncommitted files exist, commit them
git add experiments/1.802-database-seeding/method-N/
git commit -m "Complete: Database seeding implementation for Method N"

# 4. Verify files are in git
git ls-tree -r HEAD experiments/1.802-database-seeding/method-N/

# 5. Count files (should be at least 5: seed.py, factories, tests, models, README)
git ls-tree -r HEAD experiments/1.802-database-seeding/method-N/ | grep -v ".pyc" | grep -v "__pycache__" | wc -l
# Expected: >= 5 files minimum, typically 8-12 files

# 6. Verify file types exist
git ls-tree -r HEAD experiments/1.802-database-seeding/method-N/ | grep "\.py$"  # Source code
git ls-tree -r HEAD experiments/1.802-database-seeding/method-N/ | grep "test_"  # Tests
git ls-tree -r HEAD experiments/1.802-database-seeding/method-N/ | grep "README" # Docs
```

### Completion Criteria

✅ **You MAY mark complete if**:
- All verification commands succeed
- File count >= 5 (minimum: seed.py, factories, tests, models, README)
- All three file types present (code, tests, docs)
- Git shows files in correct method-N/ directory
- Seeding script runs successfully and produces expected data

❌ **You MUST NOT mark complete if**:
- Any verification command fails
- File count < 5
- Files missing any category (code, tests, or docs)
- Files exist on disk but not in git
- Files committed to wrong method directory
- Seeding script doesn't run or produces invalid data

### Consequences

**⚠️ CRITICAL**: If files are not committed to git when you mark complete, your implementation **CANNOT BE EVALUATED** and will receive a score of **0/100**.

Files that exist only on disk but not in git effectively do not exist for evaluation purposes.

---

## 🔬 Hypothesis

**Predicted Winner**: Method 2 (Specification-Driven)

**Rationale**:
- Data generation requires careful planning (what data, how much, relationships)
- Need to think through scenarios (small/medium/large, basic/rich)
- Similar to "complex error scenarios" where Method 2 excels
- Upfront design prevents data inconsistency issues

**Predicted Scores**:
- Method 2 (Specification-Driven): 92/100
- Method 4 (Adaptive TDD): 87/100
- Method 3 (TDD): 82/100
- Method 1 (Immediate): 75/100

**Reasoning**:
- **Method 2 high**: Comprehensive planning for data scenarios, relationships
- **Method 4 medium-high**: Strategic testing of data consistency
- **Method 3 medium**: TDD works but data generation less test-friendly
- **Method 1 medium-low**: Fast but might miss edge cases in data relationships

---

## 🎯 Validation Criteria

### Functional Tests

```python
def test_seed_small_dataset():
    """Test seeding produces small dataset correctly."""
    # Run: python seed.py --scale small
    # Verify:
    # - 10 organizations created
    # - 10-20 users per org
    # - 5 posts per user
    # - 3 comments per post
    # - 10 tags created
    pass

def test_data_consistency():
    """Test all foreign keys are valid."""
    # After seeding, verify:
    # - All posts have valid author_id
    # - All comments have valid post_id and author_id
    # - All users have valid org_id
    # - No orphaned records
    pass

def test_multi_tenant_isolation():
    """Test org_id consistency within each organization."""
    # Verify:
    # - User's posts have same org_id as user
    # - Post's comments have same org_id as post
    # - No cross-org contamination
    pass

def test_idempotency():
    """Test running seed twice doesn't duplicate or break."""
    # Run seed twice
    # Verify:
    # - Second run detects existing data
    # - OR clears and re-seeds (depending on strategy)
    # - No integrity errors
    pass
```

---

## 📝 Seeding Strategies to Consider

### Strategy 1: Clear and Recreate
```python
# Drop all data, seed fresh
db.drop_all()
db.create_all()
seed_all()
```

**Pros**: Simple, deterministic
**Cons**: Destructive, loses existing data

### Strategy 2: Idempotent Insert
```python
# Check if data exists, only insert if missing
if not Organization.query.filter_by(slug='acme').first():
    create_organization('acme')
```

**Pros**: Safe, preserves existing data
**Cons**: More complex logic

### Strategy 3: Truncate and Seed
```python
# Delete all data but keep schema
for table in reversed(Base.metadata.sorted_tables):
    session.execute(table.delete())
seed_all()
```

**Pros**: Fast, deterministic, keeps schema
**Cons**: Requires proper ordering (FKs)

**Your choice**: Document which strategy you chose and why.

---

## 🎯 Expected Differences Between Methods

### Method 1 (Immediate)

**Approach**: Dive in and write seeding script quickly

**Likely Implementation**:
- Single `seed.py` file with all logic
- Hardcoded data or simple random generation
- Basic error handling
- Fast but might miss edge cases

**Remember**:
- **COMMIT FREQUENTLY** - Don't lose work at the end
- Commit after creating seed.py
- Commit after creating tests
- Final commit with all deliverables before marking complete

### Method 2 (Specification-Driven)

**Approach**: Plan comprehensive seeding strategy, then implement

**Likely Implementation**:
- SEEDING_STRATEGY.md document created first
- Separate modules: factories.py, seeders.py
- Multiple seeding scenarios documented
- Configuration-driven approach
- Comprehensive documentation

**Remember**:
- Commit your specification document first
- Then commit implementation files
- Ensure all deliverables preserved in git

### Method 3 (TDD)

**Approach**: Write tests first (RED), then implement seeding (GREEN)

**Likely Implementation**:
- Test files written before seeding code
- Tests define expected data counts
- Tests validate data consistency
- Implementation driven by tests

**Remember**:
- Commit test files first (RED phase)
- Commit implementation files after tests pass (GREEN phase)
- Both test and implementation files must be in git

### Method 4 (Adaptive TDD)

**Approach**: Test strategically (critical data consistency only)

**Likely Implementation**:
- Tests for critical aspects (FK consistency, multi-tenancy)
- Skip tests for simple operations (creating tags)
- Balanced: delivery + validation
- Focus on data integrity tests

**Remember**:
- Commit tests as you write them
- Commit implementation incrementally
- **Deliver working solution first**, perfect tests second
- Don't over-invest in tests at expense of implementation (remember 1.801!)

---

## 🏁 Completion

**Status**: Ready for parallel execution across all 4 methodologies

**Standardized Baseline**:
- Models: Use Method 2's output from 1.800
  - Copy from: `experiments/1.800-sqlalchemy-orm-models/method-2/models.py`
  - This ensures all methods work with identical schema
- Migrations: Method 3's output from 1.801 (for reference)
  - Location: `experiments/1.801-database-migrations/method-3/alembic/`
  - You'll need to run migrations to set up multi-tenant schema

**Setup Instructions**:
```bash
# Each method starts with:
cd experiments/1.802-database-seeding/method-N/

# 1. Copy standardized models
cp ../../../1.800-sqlalchemy-orm-models/method-2/models.py .

# 2. Set up database (run migrations)
# Copy migration setup from 1.801 method-3 OR
# Just use Base.metadata.create_all() for testing

# 3. Start your implementation
# - Method 1: Start coding seed.py
# - Method 2: Start with SEEDING_STRATEGY.md
# - Method 3: Start with test_seed.py
# - Method 4: Plan strategic tests

# 4. COMMIT FREQUENTLY (checkpoint commits)
# 5. VERIFY before marking complete (run checklist above)
```

**Next Steps**:
1. Execute all 4 methods simultaneously
2. **Verify deliverables committed to git** (CRITICAL - learned from 1.801)
3. Measure results
4. Analyze patterns

**Connection**: Validates data population capability in database-first pattern. With 1.800 (models) + 1.801 (migrations) + 1.802 (seeding), we have complete foundation for development workflows.

---

## 📚 References

- **Previous Experiments**:
  - 1.800: ORM Models - `experiments/1.800-sqlalchemy-orm-models/`
  - 1.801: Migrations - `experiments/1.801-database-migrations/`

- **Standardized Baseline**:
  - Models: `experiments/1.800-sqlalchemy-orm-models/method-2/models.py`
  - Migrations: `experiments/1.801-database-migrations/method-3/alembic/`

- **Agent Protocols**:
  - Execution Guide: `docs/AGENT_EXPERIMENT_EXECUTION_GUIDE.md`
  - Validation Skill: `.claude/skills/validate_experiment_deliverables.md`

- **Faker Library**: https://faker.readthedocs.io/
  - For generating realistic names, emails, text, etc.

---

## 🎯 Success Metrics

Your seeding implementation will be scored on:

1. **Correctness (30 points)**:
   - Produces correct data counts
   - All foreign keys valid
   - Multi-tenant isolation maintained
   - Timestamps realistic

2. **Code Quality (25 points)**:
   - Clean, modular code (factories, seeders)
   - Type hints and docstrings
   - Error handling
   - Configuration-driven

3. **Flexibility (25 points)**:
   - Supports multiple scales (small/medium/large)
   - Supports multiple scenarios (empty/basic/rich)
   - Deterministic (seed parameter)
   - Idempotent (run multiple times safely)

4. **Testing (20 points)**:
   - Tests verify data counts
   - Tests verify data consistency
   - Tests verify idempotency
   - Tests cover edge cases

**Total: 100 points**

---

**Template Version**: 2.0 (with deliverable preservation requirements)
**Last Updated**: October 29, 2025
**Preservation Protocols**: Applied (learned from 1.801 incident)
