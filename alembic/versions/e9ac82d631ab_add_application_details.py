"""Add application date, source and separate listing and employer links."""

import sqlalchemy as sa

from alembic import op

revision = "e9ac82d631ab"
down_revision = "773ea499c832"


def upgrade() -> None:
    # Historical dates were not recorded. Use the migration date for existing rows.
    op.add_column(
        "applications",
        sa.Column(
            "applied_date",
            sa.Date(),
            nullable=False,
            server_default=sa.func.current_date(),
        ),
    )
    op.alter_column("applications", "applied_date", server_default=None)
    op.add_column(
        "applications",
        sa.Column("source", sa.String(100), nullable=False, server_default="Unknown"),
    )
    op.add_column("applications", sa.Column("job_listing_url", sa.String(2048)))
    op.add_column(
        "applications", sa.Column("employer_application_url", sa.String(2048))
    )


def downgrade() -> None:
    op.drop_column("applications", "employer_application_url")
    op.drop_column("applications", "job_listing_url")
    op.drop_column("applications", "source")
    op.drop_column("applications", "applied_date")
