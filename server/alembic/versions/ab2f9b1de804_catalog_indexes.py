"""支持列表排序、分类统计与从标签反查作品。"""

from alembic import op

revision = "ab2f9b1de804"
down_revision = "93d7218d8c6f"
branch_labels = None
depends_on = None

INDEXES = [
    ("posts", "published", "created_at"),
    ("posts", "category_id"),
    ("post_to_post_tags", "post_tag_id", "post_id"),
    ("dex", "title"),
    ("dex_to_dex_genres", "dex_genre_id", "dex_id"),
    ("media", "uploaded_at"),
    ("media_to_media_tags", "media_tag_id", "media_id"),
]


def upgrade():
    for table, *columns in INDEXES:
        op.create_index(f"ix_{table}_{columns[0]}", table, columns)


def downgrade():
    for table, *columns in reversed(INDEXES):
        op.drop_index(f"ix_{table}_{columns[0]}", table_name=table)
