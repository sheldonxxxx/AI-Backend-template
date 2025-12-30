# Alembic Database Migration Guide

## Overview

This guide provides comprehensive instructions for using Alembic database migrations in the AI Agent Backend Template project. Alembic is a database migration tool for SQLAlchemy that allows you to version control your database schema changes.

## Prerequisites

- PostgreSQL database running and accessible
- Environment variables configured (see Configuration section)
- `uv` package manager installed
- Basic understanding of SQLAlchemy models

## Configuration

Alembic is configured in the `api/` directory with the following files:

```
api/
├── alembic.ini          # Alembic configuration file
├── alembic/             # Migration directory
│   ├── env.py          # Migration environment
│   ├── README          # Alembic's default README
│   └── versions/       # Migration scripts
│       └── [revision_id]_initial_migration.py
```

### Environment Variables

Set the following environment variables for database access:

```bash
export DATABASE_HOST=localhost
export DATABASE_PORT=5432
export DATABASE_NAME=ai_backend_db
export DATABASE_USER=your_username
export DATABASE_PASSWORD=your_password
```

## Basic Workflow

### 1. Initialize Database (First Time Setup)

For new installations, create the database and run the initial migration:

```bash
# Create database (if not exists)
createdb ai_backend_db

# Run initial migration to create tables
cd api
uv run alembic upgrade head
```

### 2. Making Schema Changes

When you modify SQLModel classes in `api/models.py` or `api/database.py`:

```bash
# Generate a new migration script
cd api
uv run alembic revision --autogenerate -m "Description of changes"

# Review the generated migration in api/alembic/versions/
# Edit if necessary to ensure correctness

# Apply the migration to your database
uv run alembic upgrade head
```

### 3. Checking Migration Status

```bash
# Show current migration status
cd api
uv run alembic current

# Show migration history
uv run alembic history

# Show pending migrations
uv run alembic heads
```

## Common Commands

### Generate Migration
```bash
cd api
uv run alembic revision --autogenerate -m "add user table"
```

### Apply Migrations
```bash
# Upgrade to latest
cd api
uv run alembic upgrade head

# Upgrade to specific revision
uv run alembic upgrade abc123

# Upgrade one step
uv run alembic upgrade +1
```

### Rollback Migrations
```bash
# Downgrade to previous version
cd api
uv run alembic downgrade -1

# Downgrade to specific revision
uv run alembic downgrade abc123

# Downgrade to base (empty database)
uv run alembic downgrade base
```

### View Migration Details
```bash
# Show current revision
cd api
uv run alembic current

# Show all revisions
uv run alembic history --verbose

# Show migration SQL without executing
uv run alembic upgrade head --sql
```

## Working with Models

### Adding New Tables

1. Define your SQLModel class in `api/models.py` or `api/database.py`
2. Generate migration: `uv run alembic revision --autogenerate -m "add new_table"`
3. Apply: `uv run alembic upgrade head`

### Modifying Existing Tables

1. Update the SQLModel class (add/remove fields, change types, etc.)
2. Generate migration: `uv run alembic revision --autogenerate -m "modify table"`
3. Review the generated migration script
4. Apply: `uv run alembic upgrade head`

### Removing Tables/Columns

1. Remove or comment out the SQLModel class/field
2. Generate migration: `uv run alembic revision --autogenerate -m "remove table"`
3. Review and edit the migration if needed
4. Apply: `uv run alembic upgrade head`

## Migration Script Structure

Generated migration scripts follow this pattern:

```python
"""add user table

Revision ID: abc123def456
Revises: xyz789ghi012
Create Date: 2024-01-15 10:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel

# revision identifiers, used by Alembic.
revision: str = 'abc123def456'
down_revision: str = 'xyz789ghi012'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade operations."""
    # Create table
    op.create_table('user',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    """Downgrade operations."""
    # Drop table
    op.drop_table('user')
```

## Best Practices

### 1. Review Auto-generated Migrations

Always review `--autogenerate` migrations before applying:

```bash
# Generate migration
uv run alembic revision --autogenerate -m "changes"

# Edit the generated file in api/alembic/versions/
# Check for:
# - Correct column types
# - Proper constraints
# - Data preservation for column changes
# - Appropriate indexes
```

### 2. Test Migrations

Test migrations on a copy of production data:

```bash
# Create test database
createdb ai_backend_test

# Run migrations
DATABASE_NAME=ai_backend_test uv run alembic upgrade head

# Test your application
# ...

# Clean up
dropdb ai_backend_test
```

### 3. Backup Before Migration

Always backup your database before running migrations:

```bash
# PostgreSQL backup
pg_dump ai_backend_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Or use your backup tool
```

### 4. Migration Naming

Use descriptive migration messages:

```bash
# Good
uv run alembic revision --autogenerate -m "add user authentication fields"

# Bad
uv run alembic revision --autogenerate -m "changes"
```

### 5. Handle Data Migrations

For schema changes that require data transformation:

```python
def upgrade() -> None:
    # Add new column
    op.add_column('content', sa.Column('duration', sa.Integer(), nullable=True))

    # Populate with data
    op.execute("""
        UPDATE content SET duration = 0 WHERE duration IS NULL
    """)

    # Make column non-nullable
    op.alter_column('content', 'duration', nullable=False)
```

## Troubleshooting

### Migration Fails with "relation already exists"

This happens when tables were created manually. Solutions:

1. **Drop and recreate** (development only):
   ```bash
   uv run alembic downgrade base
   uv run alembic upgrade head
   ```

2. **Mark migration as applied** (production):
   ```bash
   uv run alembic stamp head
   ```

### Auto-generation Doesn't Detect Changes

Common causes:
- Model not imported in `alembic/env.py`
- Changes not saved to disk
- Alembic cache issues

Solutions:
1. Check imports in `api/alembic/env.py`
2. Save all files
3. Clear Alembic cache: `rm -rf api/alembic/versions/__pycache__`

### Migration Conflicts

If multiple developers create migrations:

1. **Merge conflicts**: Coordinate with team
2. **Rebase migrations**: Use `alembic merge` for parallel development
3. **Resolve manually**: Edit migration scripts to avoid conflicts

### Database Connection Issues

Ensure environment variables are set:

```bash
# Check variables
echo $DATABASE_HOST $DATABASE_NAME

# Test connection
psql -h $DATABASE_HOST -U $DATABASE_USER -d $DATABASE_NAME
```

## Advanced Usage

### Custom Migration Scripts

For complex changes, write manual migrations:

```bash
# Create empty migration
uv run alembic revision -m "custom migration"

# Edit the generated file with your custom upgrade/downgrade logic
```

### Multiple Databases

For multiple database support, modify `alembic/env.py` and `alembic.ini`.

### Integration with Application

The application automatically runs migrations on startup via `api/database.py`:

```python
def create_tables():
    """Create all database tables using migrations."""
    from alembic.config import Config
    from alembic import command

    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
```

## Resources

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Migration Cookbook](https://alembic.sqlalchemy.org/en/latest/cookbook.html)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## Quick Reference

```bash
# Setup
cd api
createdb ai_backend_db

# Basic workflow
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head

# Status
uv run alembic current
uv run alembic history

# Rollback
uv run alembic downgrade -1

# Troubleshooting
uv run alembic upgrade head --sql  # Show SQL without executing