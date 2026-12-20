"""Allow application applied dates to be unknown."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261220_nullable_applied_date"
down_revision: str | Sequence[str] | None = "e9ac82d631ab"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "applications",
        "applied_date",
        existing_type=sa.Date(),
        nullable=True,
    )


def downgrade() -> None:
    op.execute(
        "UPDATE applications "
        "SET applied_date = CURRENT_DATE "
        "WHERE applied_date IS NULL"
    )
    op.alter_column(
        "applications",
        "applied_date",
        existing_type=sa.Date(),
        nullable=False,
    )
