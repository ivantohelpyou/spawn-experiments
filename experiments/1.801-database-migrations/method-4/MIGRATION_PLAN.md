# Multi-Tenancy Migration Plan

## Overview
Transform the single-tenant blog system into a multi-tenant system using 3 incremental migrations with Adaptive TDD validation on critical operations.

## Strategy: Adaptive TDD

**Key Principle**: Test everything, but validate test quality only on critical/complex operations.

### Critical Operations (VALIDATE test quality):
1. **Data Preservation** - Test must catch data loss bugs
2. **Reversibility** - Test must verify downgrade works
3. **Foreign Key Constraints** - Test must catch orphaned data

### Simple Operations (NO validation needed):
1. Simple table creation (organizations)
2. Trivial column additions

## Migration Sequence

### Migration 1: Create Organizations Table (SIMPLE)
**File**: `001_add_organizations.py`

**Upgrade**:
- Create organizations table with: id, name, slug, created_at, updated_at
- Simple table creation - NO validation needed

**Downgrade**:
- Drop organizations table

**Tests**:
- Table created with correct schema
- Downgrade removes table

**Validation**: SKIP (simple table creation)

---

### Migration 2: Add Multi-Tenancy to Users (CRITICAL)
**File**: `002_add_org_to_users.py`

**Upgrade**:
1. Add nullable org_id column to users
2. Create default organization ("Default Organization")
3. Update all existing users to reference default org
4. Add foreign key constraint users.org_id -> organizations.id
5. Add unique constraint on (org_id, username)
6. Drop global username unique constraint

**Downgrade**:
1. Drop org-scoped unique constraint
2. Recreate global username unique constraint
3. Drop org_id column
4. Delete default organization (if no other orgs exist)

**Tests**:
- Existing users preserved after migration
- All users assigned to default org
- Can create users with same username in different orgs
- Cannot create duplicate username in same org
- Foreign key enforced
- Downgrade restores original state

**Validation**: REQUIRED
- **Data Preservation**: Create intentionally buggy migration that forgets to create default org. Test MUST fail.
- **Reversibility**: Create intentionally buggy downgrade that doesn't restore username constraint. Test MUST fail.

**SQLite Considerations**:
- Use batch mode for ALTER TABLE operations
- Cannot directly modify constraints - use table recreation strategy

---

### Migration 3: Add Multi-Tenancy to Content (CRITICAL)
**File**: `003_add_org_to_content.py`

**Upgrade**:
1. **Posts**:
   - Add nullable org_id column
   - Copy org_id from author's org
   - Add foreign key constraint
   - Add unique constraint on (org_id, slug)
   - Drop global slug unique constraint

2. **Comments**:
   - Add nullable org_id column
   - Copy org_id from post's org
   - Add foreign key constraint

3. **Tags**:
   - Add nullable org_id column
   - Assign all to default org
   - Add foreign key constraint
   - Add unique constraint on (org_id, slug)
   - Drop global slug unique constraint

**Downgrade**:
1. Drop org-scoped unique constraints
2. Recreate global unique constraints
3. Drop org_id columns from posts, comments, tags

**Tests**:
- All posts/comments/tags preserved
- org_id correctly populated from relationships
- Unique constraints work per-org
- Foreign keys enforced
- Cannot create orphaned records
- Downgrade restores original state

**Validation**: REQUIRED
- **Foreign Key Constraints**: Create intentionally buggy migration that allows orphaned comments. Test MUST fail.
- **Data Integrity**: Create intentionally buggy migration that doesn't populate org_id. Test MUST fail.

---

## Testing Strategy

### Test Structure
```python
# test_migrations.py

class TestMigration001:
    """Organizations table - simple operations"""
    def test_organizations_table_created()
    def test_downgrade_removes_table()

class TestMigration002:
    """Users multi-tenancy - CRITICAL with validation"""
    def test_existing_users_preserved()
    def test_default_org_created()
    def test_org_scoped_usernames()
    def test_foreign_key_enforced()
    def test_reversibility()

    # VALIDATION TESTS
    def test_validation_data_preservation()  # Test with buggy migration
    def test_validation_reversibility()      # Test with buggy downgrade

class TestMigration003:
    """Content multi-tenancy - CRITICAL with validation"""
    def test_posts_org_id_populated()
    def test_comments_org_id_populated()
    def test_tags_assigned_to_default_org()
    def test_org_scoped_slugs()
    def test_foreign_keys_enforced()
    def test_reversibility()

    # VALIDATION TESTS
    def test_validation_foreign_keys()       # Test orphan rejection
    def test_validation_data_integrity()     # Test org_id population
```

### Validation Technique

**For each critical operation:**

1. **RED Phase**: Write test
2. **VALIDATE**:
   - Temporarily create buggy migration
   - Run test - must FAIL
   - If test passes buggy code, fix test first
3. **GREEN Phase**: Implement correct migration
4. **Verify**: Test passes with correct code

### Example Validation Flow

```python
# Step 1: Write test (RED)
def test_existing_users_preserved():
    # Create 10 users
    # Run migration
    # Assert 10 users still exist

# Step 2: VALIDATE test quality
# Create buggy migration that doesn't create default org
# Run test - expect FAILURE
# If test passes, test is inadequate, fix it

# Step 3: GREEN - Write correct migration
# Test now passes
```

---

## SQLite Compatibility

### Challenges

1. **No ALTER COLUMN**: Cannot change nullability or add constraints to existing columns
   - **Solution**: Use batch mode operations

2. **Limited ALTER TABLE**: Cannot drop constraints
   - **Solution**: Table recreation strategy when needed

3. **Foreign Key Enforcement**: Off by default
   - **Solution**: Enable with PRAGMA foreign_keys = ON

### Batch Mode Template

```python
with op.batch_alter_table('table_name', schema=None) as batch_op:
    batch_op.add_column(sa.Column('new_col', sa.Integer(), nullable=True))
    batch_op.create_foreign_key('fk_name', 'ref_table', ['col'], ['id'])
    batch_op.create_index('idx_name', ['col'])
    batch_op.drop_index('old_idx')
```

---

## Success Criteria

### Correctness (30 points)
- Organizations table created ✓
- org_id added to all tables ✓
- Data preserved ✓
- Foreign keys work ✓

### Migration Quality (25 points)
- Reversibility verified ✓
- Incremental migrations ✓
- Safe column additions ✓

### Code Quality (25 points)
- Clear descriptions ✓
- Well-commented SQL ✓
- Alembic best practices ✓

### Testing (20 points)
- Data preservation tested ✓
- Rollback tested ✓
- Constraints tested ✓
- Adaptive validation on critical operations ✓

---

## Adaptive TDD Benefits

1. **Full Test Coverage**: Every migration tested
2. **Strategic Validation**: Only validate complex/critical operations
3. **Faster Development**: Skip validation on simple operations
4. **High Confidence**: Critical paths have verified test quality
5. **Practical Balance**: Safety without excessive overhead

---

## Commit Strategy

```bash
git commit -m "Plan: Migration strategy analyzed"
git commit -m "Test: Organizations migration test"
git commit -m "Migration: Create organizations"
git commit -m "Test: Users multi-tenancy migration"
git commit -m "Validation: Data preservation verified"
git commit -m "Validation: Reversibility verified"
git commit -m "Migration: Users multi-tenancy"
git commit -m "Test: Content multi-tenancy migration"
git commit -m "Validation: Foreign key constraints verified"
git commit -m "Migration: Content multi-tenancy"
git commit -m "COMPLETE: All migrations with Adaptive TDD"
```

---

**Status**: Ready for implementation
**Method**: Adaptive TDD (Full testing + Strategic validation)
**Confidence**: HIGH - Critical operations validated, simple operations tested
