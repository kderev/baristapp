"""Per-user extraction replay keys and catalog expense exclusions."""

import sqlalchemy as sa

from alembic import op

revision = "c31b7a08e246"
down_revision = "a9c4e2f81b3d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("extractions", sa.Column("client_id", sa.String(128), nullable=True))
    op.create_index(
        "uq_extractions_user_client", "extractions", ["user_id", "client_id"], unique=True
    )
    op.add_column(
        "budget_expenses",
        sa.Column("excluded", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("budget_expenses", "excluded")
    op.drop_index("uq_extractions_user_client", table_name="extractions")
    op.drop_column("extractions", "client_id")
