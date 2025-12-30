"""
Alembic migration script template.

This is a Jinja2 template for generating Alembic database migration scripts.
For comprehensive documentation, see: docs/guides/alembic-usage.md

Template Variables:
- message: Migration description
- up_revision: Revision ID being created
- down_revision: Revision ID being revised
- create_date: Migration creation timestamp
- imports: Additional imports needed
- upgrades: Upgrade operations
- downgrades: Downgrade operations

Dependencies:
- alembic>=1.13.0
- sqlalchemy>=2.0.0
- sqlmodel>=0.0.27
"""

"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision: str = ${repr(up_revision)}
down_revision: Union[str, Sequence[str], None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    """Upgrade schema."""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Downgrade schema."""
    ${downgrades if downgrades else "pass"}
