"""Record when a dex entry is added, leaving historical dates unknown."""

import sqlalchemy as sa
from alembic import op

revision = "93d7218d8c6f"
down_revision = "addd6d295de9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dex", sa.Column("created_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("dex", "created_at")
