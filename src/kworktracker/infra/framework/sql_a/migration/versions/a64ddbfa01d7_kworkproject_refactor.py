"""KworkProject refactor.

Revision ID: a64ddbfa01d7
Revises: 60c548259f8a
Create Date: 2026-12-08 00:38:36.986303

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy import Text
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import JSONB

# revision identifiers, used by Alembic.
revision: str = "a64ddbfa01d7"
down_revision: str | Sequence[str] | None = "60c548259f8a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "KworkProject", sa.Column("external_id", sa.BigInteger(), nullable=True)
    )
    op.add_column(
        "KworkProject",
        sa.Column(
            "snapshot",
            JSONB(none_as_null=True, astext_type=Text()),
            nullable=True,
        ),
    )

    op.execute(
        """
        UPDATE "KworkProject"
        SET external_id = (data ->> 'id')::bigint,
            snapshot = data - 'id'
        """
    )

    op.alter_column("KworkProject", "external_id", nullable=False)
    op.alter_column("KworkProject", "snapshot", nullable=False)

    op.drop_index(op.f("uq_KworkProject_data_id"), table_name="KworkProject")
    op.create_index(
        op.f("ix_KworkProject_external_id"),
        "KworkProject",
        ["external_id"],
        unique=True,
    )

    op.drop_column("KworkProject", "data")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "KworkProject",
        sa.Column(
            "data",
            postgresql.JSONB(astext_type=sa.Text()),
            autoincrement=False,
            nullable=True,
        ),
    )

    op.execute(
        """
        UPDATE "KworkProject"
        SET data = snapshot || jsonb_build_object('id', external_id)
        """
    )
    op.alter_column("KworkProject", "data", nullable=False)

    op.drop_index(op.f("ix_KworkProject_external_id"), table_name="KworkProject")
    op.create_index(
        op.f("uq_KworkProject_data_id"),
        "KworkProject",
        [sa.literal_column("((data ->> 'id'::text)::bigint)")],
        unique=True,
    )

    op.drop_column("KworkProject", "snapshot")
    op.drop_column("KworkProject", "external_id")
