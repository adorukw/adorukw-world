"""各分类的补充资料，保留旧条目。"""

import sqlalchemy as sa

from alembic import op

revision = "782d916cfa32"
down_revision = "34f81b6a029e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("dex", sa.Column("details", sa.JSON(), nullable=False, server_default="{}"))


def downgrade():
    op.drop_column("dex", "details")
