# Database Migration Plan: Multi-Tenancy Implementation

**Experiment**: 1.801 - Database Migration Management (Method 2: Specification-Driven)
**Date**: October 29, 2025
**Objective**: Transform single-tenant blog system to multi-tenant architecture
**Database**: SQLite with Alembic migrations

---

## 🎯 Migration Strategy Overview

This plan outlines a **safe, incremental, and reversible** approach to adding multi-tenancy support to the blog system. The strategy prioritizes **data preservation** and **constraint safety** through careful sequencing of operations.

### Core Principles

1. **Incremental Changes**: Break into 3 separate migrations (not monolithic)
2. **Data Safety First**: Add nullable → populate → make non-nullable
3. **Full Reversibility**: Every upgrade has complete downgrade path
4. **No Data Loss**: All existing data preserved through transformation
5. **Constraint Integrity**: Drop before modify, validate before constraint

---

## 📊 Current Schema (from Experiment 1.800)

### Tables
- **users**: `id, username, email, full_name, bio, created_at, updated_at`
- **posts**: `id, title, slug, content, author_id, published, published_at, view_count, created_at, updated_at`
- **comments**: `id, post_id, author_id, content, is_approved, created_at, updated_at`
- **tags**: `id, name, slug, created_at, updated_at`
- **post_tags**: `post_id, tag_id, created_at`

### Key Constraints
- `users.username` - UNIQUE (global)
- `users.email` - UNIQUE (global)
- `posts.slug` - UNIQUE (global)
- `tags.slug` - UNIQUE (global)
- Foreign keys with CASCADE/RESTRICT policies

---

## 🎯 Target Schema (Multi-Tenant)

### New Table
- **organizations**: `id, name, slug, created_at, updated_at`

### Modified Tables
- **users**: Add `org_id` (FK to organizations)
- **posts**: Add `org_id` (FK to organizations)
- **comments**: Add `org_id` (FK to organizations)
- **tags**: Add `org_id` (FK to organizations)

### New Constraints
- `users.(org_id, username)` - UNIQUE (org-scoped)
- `posts.(org_id, slug)` - UNIQUE (org-scoped)
- `tags.(org_id, slug)` - UNIQUE (org-scoped)

---

## 🔄 Migration Sequence

### Migration 1: Create Organizations Table
**File**: `001_add_organizations.py`
**Purpose**: Foundation table for multi-tenancy
**Complexity**: Low (new table, no dependencies)

#### Upgrade Steps
```python
1. Create organizations table with columns:
   - id (INTEGER PRIMARY KEY AUTOINCREMENT)
   - name (VARCHAR(100) NOT NULL UNIQUE)
   - slug (VARCHAR(100) NOT NULL UNIQUE)
   - created_at (TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)
   - updated_at (TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)

2. Add unique constraints on name and slug

3. Create indexes:
   - ix_organizations_slug (unique)
   - ix_organizations_name (unique)
```

#### Downgrade Steps
```python
1. Drop table organizations (cascade handled in later migrations)
```

#### Data Safety
- ✅ No existing data affected
- ✅ No foreign keys yet (established in Migration 2)
- ✅ Clean rollback (no dependencies)

---

### Migration 2: Add Multi-Tenancy to Users
**File**: `002_add_org_to_users.py`
**Purpose**: Associate users with organizations
**Complexity**: High (data migration + constraint changes)

#### Critical Challenge: SQLite Limitations

SQLite does NOT support:
- `ALTER COLUMN` to change nullability
- `ALTER TABLE ADD CONSTRAINT` for foreign keys on existing columns
- `DROP CONSTRAINT` by name

**Solution**: Table recreation strategy with `batch_alter_table`

#### Upgrade Steps (Detailed Sequence)

```python
# Step 1: Add nullable org_id column
with op.batch_alter_table('users') as batch_op:
    batch_op.add_column(sa.Column('org_id', sa.Integer, nullable=True))

# Step 2: Create default organization for existing users
op.execute("""
    INSERT INTO organizations (name, slug, created_at, updated_at)
    VALUES ('Default Organization', 'default', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
""")

# Step 3: Populate org_id for all existing users
op.execute("""
    UPDATE users
    SET org_id = (SELECT id FROM organizations WHERE slug = 'default')
    WHERE org_id IS NULL
""")

# Step 4: Make org_id non-nullable using batch table recreation
# This handles SQLite's inability to ALTER COLUMN
with op.batch_alter_table('users', recreate='always') as batch_op:
    batch_op.alter_column('org_id', nullable=False)
    batch_op.create_foreign_key(
        'fk_users_org_id',
        'organizations',
        ['org_id'],
        ['id']
    )
    # Drop old global username constraint
    batch_op.drop_constraint('users_username_key', type_='unique')
    # Add org-scoped username constraint
    batch_op.create_unique_constraint(
        'uq_users_org_username',
        ['org_id', 'username']
    )

# Step 5: Create indexes
op.create_index('ix_users_org_id', 'users', ['org_id'])
```

#### Downgrade Steps (Reverse Order)

```python
# Step 1: Drop indexes
op.drop_index('ix_users_org_id', 'users')

# Step 2: Restore original schema using batch recreation
with op.batch_alter_table('users', recreate='always') as batch_op:
    # Remove org-scoped constraint
    batch_op.drop_constraint('uq_users_org_username', type_='unique')
    # Restore global username constraint
    batch_op.create_unique_constraint('users_username_key', ['username'])
    # Drop foreign key
    batch_op.drop_constraint('fk_users_org_id', type_='foreignkey')
    # Remove column
    batch_op.drop_column('org_id')

# Step 3: Delete default organization
op.execute("DELETE FROM organizations WHERE slug = 'default'")
```

#### Data Safety Measures

1. **No Data Loss**:
   - Existing users assigned to default organization
   - All user data preserved through table recreation

2. **Constraint Safety**:
   - Column added as nullable first
   - Data populated before making non-nullable
   - Old constraints dropped before new ones added

3. **Rollback Safety**:
   - Default organization only deleted if no users reference it
   - Global username uniqueness restored
   - Original schema fully reconstructed

4. **Validation Checks**:
   ```python
   # Before making org_id non-nullable
   result = op.get_bind().execute("SELECT COUNT(*) FROM users WHERE org_id IS NULL")
   if result.scalar() > 0:
       raise Exception("Cannot proceed: some users have NULL org_id")
   ```

---

### Migration 3: Add Multi-Tenancy to Content Tables
**File**: `003_add_org_to_content.py`
**Purpose**: Associate posts, comments, tags with organizations
**Complexity**: Medium (depends on Migration 2)

#### Upgrade Steps

```python
# Step 1: Add org_id to posts (derive from author)
with op.batch_alter_table('posts') as batch_op:
    batch_op.add_column(sa.Column('org_id', sa.Integer, nullable=True))

op.execute("""
    UPDATE posts
    SET org_id = (SELECT org_id FROM users WHERE users.id = posts.author_id)
""")

with op.batch_alter_table('posts', recreate='always') as batch_op:
    batch_op.alter_column('org_id', nullable=False)
    batch_op.create_foreign_key('fk_posts_org_id', 'organizations', ['org_id'], ['id'])
    batch_op.drop_constraint('posts_slug_key', type_='unique')
    batch_op.create_unique_constraint('uq_posts_org_slug', ['org_id', 'slug'])

# Step 2: Add org_id to comments (derive from post)
with op.batch_alter_table('comments') as batch_op:
    batch_op.add_column(sa.Column('org_id', sa.Integer, nullable=True))

op.execute("""
    UPDATE comments
    SET org_id = (SELECT org_id FROM posts WHERE posts.id = comments.post_id)
""")

with op.batch_alter_table('comments', recreate='always') as batch_op:
    batch_op.alter_column('org_id', nullable=False)
    batch_op.create_foreign_key('fk_comments_org_id', 'organizations', ['org_id'], ['id'])

# Step 3: Add org_id to tags (assign to default org)
with op.batch_alter_table('tags') as batch_op:
    batch_op.add_column(sa.Column('org_id', sa.Integer, nullable=True))

op.execute("""
    UPDATE tags
    SET org_id = (SELECT id FROM organizations WHERE slug = 'default')
""")

with op.batch_alter_table('tags', recreate='always') as batch_op:
    batch_op.alter_column('org_id', nullable=False)
    batch_op.create_foreign_key('fk_tags_org_id', 'organizations', ['org_id'], ['id'])
    batch_op.drop_constraint('tags_slug_key', type_='unique')
    batch_op.create_unique_constraint('uq_tags_org_slug', ['org_id', 'slug'])

# Step 4: Create indexes
op.create_index('ix_posts_org_id', 'posts', ['org_id'])
op.create_index('ix_comments_org_id', 'comments', ['org_id'])
op.create_index('ix_tags_org_id', 'tags', ['org_id'])
```

#### Downgrade Steps

```python
# Reverse order of upgrade steps
# Drop indexes first, then batch recreate tables without org_id
# Restore global unique constraints for posts.slug and tags.slug
```

#### Data Safety

1. **Derived Data**:
   - Posts inherit org_id from their author
   - Comments inherit org_id from their post
   - Tags assigned to default organization

2. **Referential Integrity**:
   - All foreign keys validated before constraints added
   - No orphaned records created

3. **Constraint Validation**:
   ```python
   # Validate all posts can derive org_id
   result = op.get_bind().execute("""
       SELECT COUNT(*) FROM posts p
       LEFT JOIN users u ON p.author_id = u.id
       WHERE u.org_id IS NULL
   """)
   if result.scalar() > 0:
       raise Exception("Some posts have authors without org_id")
   ```

---

## 🛡️ SQLite Workarounds & Solutions

### Challenge 1: ALTER COLUMN Not Supported

**Problem**: Cannot change column nullability with `ALTER COLUMN`

**Solution**: Use Alembic's `batch_alter_table` with `recreate='always'`

```python
with op.batch_alter_table('tablename', recreate='always') as batch_op:
    batch_op.alter_column('column_name', nullable=False)
```

**How It Works**:
1. Creates temporary table with new schema
2. Copies data from original table
3. Drops original table
4. Renames temporary table to original name
5. Recreates all indexes and constraints

### Challenge 2: Named Constraint Modification

**Problem**: SQLite doesn't support `ALTER TABLE DROP CONSTRAINT`

**Solution**: Include constraint operations in `batch_alter_table`

```python
with op.batch_alter_table('users', recreate='always') as batch_op:
    batch_op.drop_constraint('old_constraint', type_='unique')
    batch_op.create_unique_constraint('new_constraint', ['col1', 'col2'])
```

### Challenge 3: Foreign Key Enforcement

**Problem**: SQLite foreign keys are disabled by default

**Solution**: Enable in Alembic `env.py`

```python
def run_migrations_online():
    connectable = engine_from_config(...)
    with connectable.connect() as connection:
        connection.execute("PRAGMA foreign_keys=ON")  # Enable FK checks
        context.configure(connection=connection, ...)
```

### Challenge 4: Unique Constraint Discovery

**Problem**: Need to know exact constraint names for dropping

**Solution**: Use Alembic's reflection or SQLite introspection

```python
# Let Alembic discover constraints automatically
with op.batch_alter_table('users', reflect_args=[Base.metadata]) as batch_op:
    # Alembic handles constraint discovery
    pass
```

---

## 🧪 Testing Strategy

### Test 1: Data Preservation
```python
def test_migration_preserves_all_data():
    """Verify no data loss during migration"""
    # Create test data
    users_before = create_test_users(10)
    posts_before = create_test_posts(20)
    comments_before = create_test_comments(50)
    tags_before = create_test_tags(5)

    # Run migrations
    alembic.upgrade('head')

    # Verify counts
    assert count_users() == 10
    assert count_posts() == 20
    assert count_comments() == 50
    assert count_tags() == 5

    # Verify content integrity
    for user in users_before:
        db_user = get_user(user.id)
        assert db_user.username == user.username
        assert db_user.email == user.email
```

### Test 2: Reversibility
```python
def test_full_migration_cycle():
    """Test upgrade → downgrade → upgrade preserves data"""
    # Initial data
    create_test_data()
    snapshot1 = database_snapshot()

    # Upgrade
    alembic.upgrade('head')

    # Verify multi-tenancy works
    assert has_column('users', 'org_id')
    assert default_org_exists()

    # Downgrade
    alembic.downgrade('base')

    # Verify original schema restored
    assert not has_column('users', 'org_id')
    assert not table_exists('organizations')
    snapshot2 = database_snapshot()

    # Data should match original (minus org data)
    assert snapshot1['users'] == snapshot2['users']
    assert snapshot1['posts'] == snapshot2['posts']
```

### Test 3: Multi-Tenant Isolation
```python
def test_org_scoped_uniqueness():
    """Verify org-scoped constraints work correctly"""
    alembic.upgrade('head')

    org1 = create_organization('Org 1', 'org-1')
    org2 = create_organization('Org 2', 'org-2')

    # Same username in different orgs - should succeed
    user1 = create_user(org1.id, 'john', 'john@org1.com')
    user2 = create_user(org2.id, 'john', 'john@org2.com')
    assert user1.id != user2.id

    # Same username in same org - should fail
    with pytest.raises(IntegrityError):
        create_user(org1.id, 'john', 'john2@org1.com')

    # Same slug in different orgs - should succeed
    post1 = create_post(org1.id, user1.id, 'Welcome', 'welcome')
    post2 = create_post(org2.id, user2.id, 'Welcome', 'welcome')
    assert post1.id != post2.id
```

### Test 4: Foreign Key Integrity
```python
def test_foreign_key_constraints():
    """Verify all foreign keys work correctly"""
    alembic.upgrade('head')

    org = create_organization('Test Org', 'test-org')
    user = create_user(org.id, 'testuser', 'test@example.com')

    # Verify FK constraints enforced
    with pytest.raises(IntegrityError):
        # Cannot create user with invalid org_id
        create_user(9999, 'baduser', 'bad@example.com')

    # Verify cascade behavior preserved
    post = create_post(org.id, user.id, 'Test', 'test')
    comment = create_comment(post.id, user.id, 'Nice post!')

    delete_post(post.id)
    assert not comment_exists(comment.id)  # Should cascade
```

### Test 5: Incremental Migration
```python
def test_migrations_run_individually():
    """Verify each migration can run independently"""
    # Migration 1 only
    alembic.upgrade('001')
    assert table_exists('organizations')
    assert not has_column('users', 'org_id')
    alembic.downgrade('base')

    # Migration 1 + 2
    alembic.upgrade('002')
    assert has_column('users', 'org_id')
    assert not has_column('posts', 'org_id')
    alembic.downgrade('base')

    # All migrations
    alembic.upgrade('head')
    assert has_column('posts', 'org_id')
    assert has_column('comments', 'org_id')
    assert has_column('tags', 'org_id')
```

---

## 🚨 Risk Assessment & Mitigation

### Risk 1: Data Loss During Column Addition
**Severity**: CRITICAL
**Probability**: Low (if sequence followed)
**Mitigation**:
- Always add columns as nullable first
- Populate data before making non-nullable
- Add validation checks before constraint changes
- Test rollback path thoroughly

### Risk 2: Constraint Conflicts
**Severity**: HIGH
**Probability**: Medium (SQLite limitations)
**Mitigation**:
- Use batch_alter_table for all schema changes
- Drop old constraints before adding new ones
- Test constraint enforcement after each migration
- Document exact constraint names

### Risk 3: Foreign Key Violations
**Severity**: HIGH
**Probability**: Low (with data derivation)
**Mitigation**:
- Derive org_id from related tables (posts from users, comments from posts)
- Validate all FKs before adding constraints
- Enable PRAGMA foreign_keys during migrations
- Add explicit validation queries

### Risk 4: Incomplete Rollback
**Severity**: MEDIUM
**Probability**: Medium (complex migrations)
**Mitigation**:
- Test downgrade immediately after each upgrade
- Verify data preservation in both directions
- Document expected state after each rollback
- Use database snapshots for verification

### Risk 5: Performance Impact
**Severity**: LOW
**Probability**: Medium (table recreations)
**Mitigation**:
- Batch operations use transactions
- Table recreation is atomic in SQLite
- Minimal impact for blog-scale data
- Consider maintenance window for large datasets

---

## 📋 Pre-Migration Checklist

Before running migrations in production:

- [ ] **Backup database** (full copy of SQLite file)
- [ ] **Test on copy** (run all migrations on backup first)
- [ ] **Verify data counts** (record current table row counts)
- [ ] **Check disk space** (table recreation needs temp space)
- [ ] **Enable foreign keys** (PRAGMA foreign_keys=ON in env.py)
- [ ] **Review migration logs** (Alembic version history clean)
- [ ] **Test rollback path** (downgrade works on test copy)
- [ ] **Document state** (current schema version and data snapshot)

---

## 📋 Post-Migration Validation

After running migrations:

- [ ] **Verify all tables exist** (organizations + modified tables)
- [ ] **Validate data counts** (same number of users, posts, comments, tags)
- [ ] **Check foreign keys** (all org_id values valid)
- [ ] **Test constraints** (org-scoped uniqueness works)
- [ ] **Verify indexes** (all expected indexes present)
- [ ] **Test application** (application code works with new schema)
- [ ] **Review migration history** (Alembic version matches expected)
- [ ] **Document changes** (update schema documentation)

---

## 🎯 Success Criteria

### Functional Requirements
✅ Organizations table created with proper constraints
✅ All tables have org_id foreign key to organizations
✅ Existing data preserved (no data loss)
✅ Default organization created for existing users
✅ Org-scoped unique constraints replace global ones
✅ Foreign key relationships maintained

### Quality Requirements
✅ Three separate migration files (incremental)
✅ Each migration has working upgrade and downgrade
✅ No data loss on upgrade → downgrade → upgrade cycle
✅ SQLite limitations handled with batch operations
✅ Comprehensive comments in migration code
✅ All validation checks pass

### Testing Requirements
✅ Data preservation test passes
✅ Reversibility test passes
✅ Multi-tenant isolation test passes
✅ Foreign key integrity test passes
✅ Incremental migration test passes

---

## 📚 References

### Alembic Documentation
- Batch operations: https://alembic.sqlalchemy.org/en/latest/batch.html
- Auto-generate: https://alembic.sqlalchemy.org/en/latest/autogenerate.html
- Migration environment: https://alembic.sqlalchemy.org/en/latest/tutorial.html

### SQLite Limitations
- ALTER TABLE support: https://www.sqlite.org/lang_altertable.html
- Foreign key constraints: https://www.sqlite.org/foreignkeys.html
- Table recreation strategy: SQLite's limited ALTER support necessitates full table recreation

### SQLAlchemy 2.0
- Batch operations: Handles SQLite limitations transparently
- Constraint reflection: Automatic discovery of existing constraints
- Foreign key support: Proper CASCADE/RESTRICT behavior

---

## 📝 Migration Execution Commands

```bash
# Initialize Alembic (first time only)
alembic init alembic

# Create a new migration
alembic revision -m "description"

# Upgrade to latest
alembic upgrade head

# Upgrade one step
alembic upgrade +1

# Downgrade one step
alembic downgrade -1

# Downgrade to base
alembic downgrade base

# Show current version
alembic current

# Show migration history
alembic history

# Show SQL without executing
alembic upgrade head --sql
```

---

**Document Status**: FINAL
**Review Date**: October 29, 2025
**Next Review**: After migration implementation
**Approved By**: Specification-Driven Development Methodology
