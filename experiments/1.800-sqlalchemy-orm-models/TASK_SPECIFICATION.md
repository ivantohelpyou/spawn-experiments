# Experiment 1.800: SQLAlchemy ORM Model Creation

**Series**: 1.8XX - Database Integrations (Viability Study)
**Date**: October 29, 2025
**Pattern Under Test**: Database-First Layered Architecture - Foundation Layer

---

## 🎯 Experiment Objective

Create SQLAlchemy ORM models for a blog system with proper relationships, constraints, and validation. This tests the **database foundation layer (Layers 1-3)** of the database-first architecture pattern.

**Research Question**: Which AI development methodology produces the highest quality database models with proper referential integrity and constraint enforcement?

---

## 📋 Task Requirements

### Domain: Simple Blog System

**Entities**:
1. **User** - Blog authors and commenters
2. **Post** - Blog articles
3. **Comment** - Comments on posts
4. **Tag** - Categorization tags for posts

### Functional Requirements

#### 1. User Model
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `username`: Unique, required, max 50 characters
  - `email`: Unique, required, valid email format
  - `full_name`: Optional, max 100 characters
  - `bio`: Optional text field
  - `created_at`: Timestamp (UTC), auto-set on creation
  - `updated_at`: Timestamp (UTC), auto-update on modification

- **Relationships**:
  - One-to-many with Post (a user can write many posts)
  - One-to-many with Comment (a user can write many comments)

- **Constraints**:
  - Username must be lowercase alphanumeric with underscores only
  - Email must be valid format

#### 2. Post Model
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `title`: Required, max 200 characters
  - `slug`: Unique, required, URL-friendly version of title
  - `content`: Required text field
  - `author_id`: Foreign key to User, required
  - `published`: Boolean, default False
  - `published_at`: Timestamp (UTC), nullable
  - `view_count`: Integer, default 0, non-negative
  - `created_at`: Timestamp (UTC), auto-set on creation
  - `updated_at`: Timestamp (UTC), auto-update on modification

- **Relationships**:
  - Many-to-one with User (author)
  - One-to-many with Comment
  - Many-to-many with Tag

- **Constraints**:
  - Slug must be unique and URL-safe (lowercase, hyphens, alphanumeric)
  - Published_at must be set when published is True
  - View_count must be non-negative
  - Cannot delete author if they have published posts (foreign key constraint)

#### 3. Comment Model
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `post_id`: Foreign key to Post, required
  - `author_id`: Foreign key to User, required
  - `content`: Required text field, max 1000 characters
  - `is_approved`: Boolean, default False
  - `created_at`: Timestamp (UTC), auto-set on creation
  - `updated_at`: Timestamp (UTC), auto-update on modification

- **Relationships**:
  - Many-to-one with Post
  - Many-to-one with User (author)

- **Constraints**:
  - Cannot comment on unpublished posts
  - Cascade delete when post is deleted
  - Author cannot be deleted if they have comments (foreign key constraint)

#### 4. Tag Model
- **Fields**:
  - `id`: Primary key (auto-increment)
  - `name`: Unique, required, max 30 characters
  - `slug`: Unique, required, URL-friendly version of name
  - `created_at`: Timestamp (UTC), auto-set on creation

- **Relationships**:
  - Many-to-many with Post (via association table)

- **Constraints**:
  - Name must be unique (case-insensitive)
  - Slug must be URL-safe

#### 5. PostTag Association Table
- **Fields**:
  - `post_id`: Foreign key to Post, primary key component
  - `tag_id`: Foreign key to Tag, primary key component
  - `created_at`: Timestamp (UTC), auto-set on creation

- **Constraints**:
  - Composite primary key (post_id, tag_id)
  - Cascade delete when post or tag is deleted

---

## 🎯 Technical Requirements

### Database Configuration
- **Database**: SQLite (for testing)
- **ORM**: SQLAlchemy 2.0+
- **Python**: 3.10+

### Code Quality Requirements

1. **Models Module** (`models.py`):
   - All model classes properly defined
   - Relationships configured with proper cascade behavior
   - Constraints defined at database level (not just application level)
   - Type hints for all fields
   - Docstrings for classes

2. **Mixins** (if appropriate):
   - StandardMetadataMixin for created_at/updated_at pattern
   - Reusable across models

3. **Utilities** (if needed):
   - Slug generation function
   - Email validation
   - Username validation

4. **Database Initialization**:
   - Function to create all tables
   - Function to drop all tables (for testing)
   - Database session management

---

## ✅ Success Criteria

### Correctness (30 points)
1. All models defined with correct fields and types (10 points)
2. All relationships configured correctly (10 points)
3. All constraints enforced at database level (10 points)

### Architecture (25 points)
1. Proper separation of concerns (models, mixins, utilities) (10 points)
2. Reusable patterns (mixins, base classes) (8 points)
3. Clear, maintainable code structure (7 points)

### Code Quality (25 points)
1. Type hints used consistently (8 points)
2. Docstrings for all classes and key functions (8 points)
3. Clean, readable code (9 points)

### Testing (20 points)
1. Tests for constraint violations (8 points)
2. Tests for cascade behavior (6 points)
3. Tests for relationship integrity (6 points)

**Total**: 100 points

---

## 📊 Test Cases Required

### Constraint Validation Tests
1. User with duplicate username/email fails
2. Post with negative view_count fails
3. Comment on unpublished post fails (if enforced)
4. Tag with duplicate name fails

### Relationship Tests
1. Creating post with author creates proper foreign key
2. Deleting user with published posts fails
3. Deleting post cascades to comments
4. Many-to-many tag assignment works

### Data Integrity Tests
1. Timestamps auto-populate on creation
2. Updated_at changes on modification
3. Slug generation works correctly
4. Published_at set when published=True

---

## 🔬 Hypothesis

**Predicted Winner**: Method 3 (Test-Driven Development)

**Rationale**:
- Database schemas are well-defined contracts (deterministic)
- Constraints have clear pass/fail validation
- TDD excels at algorithmic, well-specified problems
- Similar to simple algorithms where M3 performed well

**Predicted Scores**:
- Method 3 (TDD): 88/100
- Method 4 (Adaptive TDD): 86/100
- Method 2 (Specification-Driven): 78/100 ⚠️ May over-engineer
- Method 1 (Immediate): 74/100

**Why Method 2 might fail**: Risk of over-engineering with multi-package architecture, complex abstraction layers, unnecessary enterprise patterns for straightforward ORM models.

---

## 🚀 Deliverables

Each method produces:

1. **Code**:
   - `models.py` - All SQLAlchemy models
   - `requirements.txt` - Dependencies
   - `README.md` - Setup and usage instructions

2. **Tests**:
   - `test_models.py` - Comprehensive model tests
   - Test constraint violations
   - Test relationship integrity
   - Test cascade behavior

3. **Demo** (optional):
   - `demo.py` - Script showing model usage
   - Create sample data
   - Query examples

---

## 📏 Evaluation Criteria

### Correctness Checks
- [ ] All 4 models defined
- [ ] All foreign keys configured
- [ ] Unique constraints work
- [ ] Cascade deletes work
- [ ] Timestamps auto-populate
- [ ] Check constraints enforced

### Architecture Checks
- [ ] Code is organized logically
- [ ] Mixins used where appropriate
- [ ] No code duplication
- [ ] Clean separation of concerns

### Quality Checks
- [ ] Type hints present
- [ ] Docstrings present
- [ ] Code is readable
- [ ] No unnecessary complexity

### Testing Checks
- [ ] All constraints tested
- [ ] All relationships tested
- [ ] Edge cases covered
- [ ] Tests are clear and maintainable

---

## 🎓 Learning Objectives

This experiment tests:
1. Which methodology produces cleanest database models
2. Whether TDD prevents over-engineering at database layer
3. How well each methodology handles constraint-driven design
4. Quality of test coverage for data integrity

**Connection to Pattern**: This validates the foundation layer (1-3) of database-first architecture. Stable database foundation is critical for upper layers (API, CLI, Frontend).

---

**Status**: Ready for parallel execution across all 4 methodologies
**Next**: Execute all 4 methods simultaneously, measure results, analyze patterns
