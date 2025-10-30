# Experiment 1.801: Database Migration Management

**Series**: 1.8XX - Database Integrations (Viability Study)
**Date**: October 29, 2025
**Pattern Under Test**: Database-First Layered Architecture - Schema Evolution (Layer 3)
**Builds On**: Experiment 1.800 (ORM Models)

---

## 🎯 Experiment Objective

Create Alembic database migrations for schema evolution, testing the ability to safely modify database structure while preserving data integrity. This validates **schema evolution capabilities** in the database-first architecture pattern.

**Research Question**: Which AI development methodology produces the highest quality database migrations with proper rollback and data safety?

---

## 📋 Task Requirements

### Starting Point: Blog System from 1.800

Use the blog system models (User, Post, Comment, Tag) as the starting schema.

### Migration Scenario: Add Multi-Tenancy Support

Transform the single-tenant blog system into a multi-tenant system where multiple organizations can have isolated blogs.

---

## 🎯 Required Migrations

### Migration 1: Add Organizations Table

**Upgrade**:
```sql
CREATE TABLE organizations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

**Downgrade**:
```sql
DROP TABLE organizations;
```

---

### Migration 2: Add org_id to Users Table

**Upgrade**:
```sql
-- Add nullable column first (existing users need null)
ALTER TABLE users ADD COLUMN org_id INTEGER;

-- Create default organization for existing users
INSERT INTO organizations (name, slug) VALUES ('Default Organization', 'default');

-- Update existing users to belong to default org
UPDATE users SET org_id = (SELECT id FROM organizations WHERE slug = 'default');

-- Make org_id non-nullable
-- Note: SQLite doesn't support ALTER COLUMN, need recreation strategy

-- Add foreign key constraint
ALTER TABLE users ADD CONSTRAINT fk_users_org_id FOREIGN KEY (org_id) REFERENCES organizations(id);

-- Add unique constraint on (org_id, username) - usernames unique within org only
CREATE UNIQUE INDEX uq_users_org_username ON users (org_id, username);

-- Drop old unique constraint on username (now unique per org)
DROP INDEX users_username_key;
```

**Downgrade**:
```sql
-- Remove constraints
DROP INDEX uq_users_org_username;

-- Recreate global username unique constraint
CREATE UNIQUE INDEX users_username_key ON users (username);

-- Remove org_id column
ALTER TABLE users DROP COLUMN org_id;

-- Delete default organization
DELETE FROM organizations WHERE slug = 'default';
```

---

### Migration 3: Add org_id to Posts, Comments, Tags

**Upgrade**:
```sql
-- Posts
ALTER TABLE posts ADD COLUMN org_id INTEGER;
UPDATE posts SET org_id = (SELECT org_id FROM users WHERE users.id = posts.author_id);
-- Add FK constraint
ALTER TABLE posts ADD CONSTRAINT fk_posts_org_id FOREIGN KEY (org_id) REFERENCES organizations(id);

-- Comments
ALTER TABLE comments ADD COLUMN org_id INTEGER;
UPDATE comments SET org_id = (SELECT org_id FROM posts WHERE posts.id = comments.post_id);
ALTER TABLE comments ADD CONSTRAINT fk_comments_org_id FOREIGN KEY (org_id) REFERENCES organizations(id);

-- Tags
ALTER TABLE tags ADD COLUMN org_id INTEGER;
-- For existing tags, assign to default org
UPDATE tags SET org_id = (SELECT id FROM organizations WHERE slug = 'default');
ALTER TABLE tags ADD CONSTRAINT fk_tags_org_id FOREIGN KEY (org_id) REFERENCES organizations(id);

-- Make slugs unique per organization
CREATE UNIQUE INDEX uq_posts_org_slug ON posts (org_id, slug);
DROP INDEX posts_slug_key;

CREATE UNIQUE INDEX uq_tags_org_slug ON tags (org_id, slug);
DROP INDEX tags_slug_key;
```

**Downgrade**:
```sql
-- Remove org-scoped unique constraints
DROP INDEX uq_posts_org_slug;
DROP INDEX uq_tags_org_slug;

-- Recreate global unique constraints
CREATE UNIQUE INDEX posts_slug_key ON posts (slug);
CREATE UNIQUE INDEX tags_slug_key ON tags (slug);

-- Remove org_id columns
ALTER TABLE posts DROP COLUMN org_id;
ALTER TABLE comments DROP COLUMN org_id;
ALTER TABLE tags DROP COLUMN org_id;
```

---

## 🎯 Technical Requirements

### Migration Framework
- **Tool**: Alembic
- **Database**: SQLite (for testing)
- **Python**: 3.10+
- **ORM**: SQLAlchemy 2.0+ (from Experiment 1.800)

### Migration Quality Requirements

1. **Reversibility**:
   - All migrations must have working `upgrade()` and `downgrade()` functions
   - Downgrade must restore exact previous state
   - No data loss on up-down-up cycle

2. **Data Safety**:
   - Existing data must be preserved
   - Default organization created for existing users
   - All foreign keys validated before constraints added
   - No orphaned records

3. **Constraint Safety**:
   - Add nullable columns first, populate, then make non-nullable
   - Drop constraints before dropping columns
   - Recreate indexes with correct scope

4. **SQLite Compatibility**:
   - Handle SQLite limitations (no ALTER COLUMN, limited ALTER TABLE)
   - Use batch operations where needed
   - Document workarounds

---

## ✅ Success Criteria

### Correctness (30 points)
1. Organizations table created correctly (5 points)
2. org_id added to all tables (10 points)
3. Data migration preserves existing records (10 points)
4. Foreign key constraints work (5 points)

### Migration Quality (25 points)
1. Reversibility - up/down/up preserves data (10 points)
2. Incremental migrations (not one big bang) (8 points)
3. Safe column additions (nullable first) (7 points)

### Code Quality (25 points)
1. Clear migration descriptions (8 points)
2. Well-commented SQL (8 points)
3. Alembic best practices (9 points)

### Testing (20 points)
1. Test data preservation (8 points)
2. Test rollback functionality (7 points)
3. Test constraint enforcement (5 points)

**Total**: 100 points

---

## 📊 Deliverables

Each method produces:

1. **Alembic Configuration**:
   - `alembic.ini` - Configuration file
   - `alembic/env.py` - Migration environment
   - `alembic/versions/` - Migration files

2. **Migration Files**:
   - `001_add_organizations.py` - Create organizations table
   - `002_add_org_to_users.py` - Add multi-tenancy to users
   - `003_add_org_to_content.py` - Add multi-tenancy to posts/comments/tags

3. **Test Suite**:
   - `test_migrations.py` - Test migration up/down/up cycles
   - Test data preservation
   - Test constraint enforcement

4. **Documentation**:
   - `README.md` - Migration guide
   - `MIGRATION_PLAN.md` - Strategy and rationale

---

## 🔬 Hypothesis

**Predicted Winner**: Method 2 (Specification-Driven)

**Rationale**:
- Complex multi-step process (3 migrations)
- Data safety critical (must not lose existing records)
- Rollback planning essential
- Similar to "complex error scenarios" where M2 excels
- Needs comprehensive upfront design of migration sequence

**Predicted Scores**:
- Method 2 (Specification-Driven): 93/100
- Method 4 (Adaptive TDD): 88/100
- Method 3 (TDD): 80/100
- Method 1 (Immediate): 72/100

**Why Method 1 might fail**: Migrations are destructive if wrong - immediate implementation risks data loss.

---

## 🎯 Validation Criteria

### Data Preservation Test
```python
def test_migration_preserves_data():
    # Create test data
    create_users(10)
    create_posts(20)
    create_comments(50)

    # Run migrations
    alembic.upgrade('head')

    # Verify all data still exists
    assert count_users() == 10
    assert count_posts() == 20
    assert count_comments() == 50
    assert all_foreign_keys_valid()
```

### Reversibility Test
```python
def test_migration_reversibility():
    # Start state
    initial_data = snapshot_database()

    # Upgrade
    alembic.upgrade('head')

    # Downgrade
    alembic.downgrade('base')

    # Should match initial state
    assert snapshot_database() == initial_data
```

### Multi-Tenant Isolation Test
```python
def test_multi_tenant_isolation():
    # Create two orgs
    org1 = create_org('Org 1')
    org2 = create_org('Org 2')

    # Same username in different orgs should be allowed
    user1 = create_user(org1, username='john')
    user2 = create_user(org2, username='john')

    # Same slug in different orgs should be allowed
    post1 = create_post(org1, slug='welcome')
    post2 = create_post(org2, slug='welcome')

    assert user1.id != user2.id
    assert post1.id != post2.id
```

---

## 🏗️ SQLite Migration Challenges

### Challenge 1: No ALTER COLUMN Support

SQLite doesn't support `ALTER COLUMN` to change nullability or add constraints to existing columns.

**Workaround**: Batch operations
```python
with op.batch_alter_table('users') as batch_op:
    batch_op.add_column(sa.Column('org_id', sa.Integer, nullable=True))
    # ... populate data ...
    batch_op.alter_column('org_id', nullable=False)
```

### Challenge 2: Limited ALTER TABLE

Cannot add constraints to existing columns.

**Workaround**: Table recreation strategy
```python
# Create new table with desired schema
op.create_table('users_new', ...)

# Copy data
op.execute('INSERT INTO users_new SELECT * FROM users')

# Drop old table
op.drop_table('users')

# Rename new table
op.rename_table('users_new', 'users')
```

### Challenge 3: Deferred Foreign Keys

SQLite deferred constraint checking.

**Workaround**: Explicit PRAGMA
```python
op.execute('PRAGMA foreign_keys = ON')
```

---

## 📝 Migration Best Practices to Test

1. **Incremental Changes**: 3 migrations, not 1 monolithic
2. **Data Safety**: Populate before constraints
3. **Reversibility**: Every upgrade has downgrade
4. **Idempotency**: Can re-run migrations safely
5. **Clear Naming**: Migration names describe changes
6. **Comments**: SQL operations explained

---

## 🎯 Expected Differences Between Methods

### Method 1 (Immediate)
- Likely: 1 large migration instead of 3 incremental
- Risk: Data loss if wrong order
- Fast but potentially unsafe

### Method 2 (Specification-Driven)
- Likely: Comprehensive migration plan document
- Safe: Careful sequencing of operations
- Handles SQLite limitations explicitly

### Method 3 (TDD)
- Likely: Tests written first, then migrations
- Safe: Tests catch data loss
- May miss migration strategy edge cases

### Method 4 (Adaptive TDD)
- Likely: Strategic tests on critical migrations
- Balanced: Safety + speed
- Validates data preservation on complex steps

---

**Status**: Ready for parallel execution across all 4 methodologies
**Next**: Execute all 4 methods simultaneously, measure results, analyze patterns
**Connection**: Validates schema evolution capability in database-first pattern
