"""内容管理、图鉴进度、历史记录和站点设置。

Revision ID: 34f81b6a029e
Revises: ab2f9b1de804
Create Date: 2026-12-17 08:23:35.586265

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "34f81b6a029e"
down_revision: Union[str, Sequence[str], None] = "ab2f9b1de804"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 在批量重建表之前修正旧的倒序日期，收录时间未知时仍保留空值。
    op.execute(
        "UPDATE dex SET start_date=finish_date, finish_date=start_date WHERE start_date>finish_date"
    )
    op.execute(
        "UPDATE dex SET status='in_progress' WHERE status IN ('playing','watching','listening','reading','doing')"
    )
    op.create_table(
        "site_settings",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("config", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "dex_logs",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("dex_id", sa.String(), nullable=False),
        sa.Column("log_date", sa.String(), nullable=False),
        sa.Column("progress", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["dex_id"], ["dex.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("dex_logs", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_dex_logs_dex_id"), ["dex_id"], unique=False)

    op.create_table(
        "post_revisions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("post_id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["posts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("post_revisions", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_post_revisions_post_id"), ["post_id"], unique=False)

    op.create_table(
        "post_to_dex",
        sa.Column("post_id", sa.String(), nullable=False),
        sa.Column("dex_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["dex_id"], ["dex.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["post_id"], ["posts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("post_id", "dex_id"),
    )
    with op.batch_alter_table("post_to_dex", schema=None) as batch_op:
        batch_op.create_index("ix_post_to_dex_reverse", ["dex_id", "post_id"], unique=False)

    with op.batch_alter_table("dex", schema=None) as batch_op:
        batch_op.add_column(sa.Column("updated_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))
        batch_op.create_check_constraint("ck_dex_rating", "rating BETWEEN 0 AND 10")
        batch_op.create_check_constraint(
            "ck_dex_progress", "progress >= 0 AND progress_total > 0 AND progress <= progress_total"
        )
        batch_op.create_check_constraint("ck_dex_dates", "finish_date >= start_date")
        batch_op.add_column(sa.Column("favorite", sa.Boolean(), server_default="0", nullable=False))
        batch_op.add_column(sa.Column("progress", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("progress_total", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("progress_unit", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("platform", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("country", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("source_url", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("private_note", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("cover_media_id", sa.String(), nullable=True))
        batch_op.alter_column(
            "status",
            existing_type=sa.VARCHAR(length=9),
            type_=sa.Enum(
                "planned", "in_progress", "paused", "completed", "dropped", name="dex_status_enum"
            ),
            existing_nullable=False,
        )
        batch_op.alter_column("rating", existing_type=sa.FLOAT(), nullable=True)
        batch_op.create_index(batch_op.f("ix_dex_cover_media_id"), ["cover_media_id"], unique=False)
        batch_op.create_foreign_key(
            "fk_dex_cover", "media", ["cover_media_id"], ["id"], ondelete="RESTRICT"
        )

    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.add_column(sa.Column("original_name", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("file_hash", sa.String(length=64), nullable=True))
        batch_op.add_column(sa.Column("description", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("alt_text", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("updated_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))
        batch_op.create_index(batch_op.f("ix_media_file_hash"), ["file_hash"], unique=False)

    with op.batch_alter_table("post_categories", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False)
        )
        batch_op.add_column(sa.Column("visible", sa.Boolean(), server_default="1", nullable=False))
        batch_op.add_column(sa.Column("cover_image", sa.String(), nullable=True))

    with op.batch_alter_table(
        "posts", naming_convention={"fk": "fk_%(table_name)s_%(column_0_name)s"}
    ) as batch_op:
        batch_op.add_column(sa.Column("published_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("pinned", sa.Boolean(), server_default="0", nullable=False))
        batch_op.add_column(
            sa.Column("visibility", sa.String(), server_default="public", nullable=False)
        )
        batch_op.add_column(sa.Column("source_url", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("cover_media_id", sa.String(), nullable=True))
        batch_op.drop_index(batch_op.f("ix_posts_published"))
        batch_op.create_index(
            "ix_posts_published", ["published", "deleted_at", "published_at"], unique=False
        )
        batch_op.create_index(
            batch_op.f("ix_posts_cover_media_id"), ["cover_media_id"], unique=False
        )
        batch_op.drop_constraint("fk_posts_category_id", type_="foreignkey")
        batch_op.create_foreign_key(
            "fk_posts_cover", "media", ["cover_media_id"], ["id"], ondelete="RESTRICT"
        )
        batch_op.create_foreign_key(
            "fk_posts_category_id", "post_categories", ["category_id"], ["id"], ondelete="RESTRICT"
        )

    op.execute("UPDATE dex SET rating=NULL WHERE rating=0")
    op.execute("UPDATE posts SET published_at=created_at WHERE published=1")


def downgrade() -> None:
    op.execute("UPDATE dex SET rating=0 WHERE rating IS NULL")
    op.execute("UPDATE dex SET status='doing' WHERE status IN ('in_progress','paused')")
    op.execute("UPDATE posts SET published=0 WHERE visibility='private' OR deleted_at IS NOT NULL")
    with op.batch_alter_table(
        "posts", naming_convention={"fk": "fk_%(table_name)s_%(column_0_name)s"}
    ) as batch_op:
        batch_op.drop_constraint("fk_posts_category_id", type_="foreignkey")
        batch_op.drop_constraint("fk_posts_cover", type_="foreignkey")
        batch_op.create_foreign_key(
            "fk_posts_category_id", "post_categories", ["category_id"], ["id"], ondelete="SET NULL"
        )
        batch_op.drop_index(batch_op.f("ix_posts_cover_media_id"))
        batch_op.drop_index("ix_posts_published")
        batch_op.create_index(
            batch_op.f("ix_posts_published"), ["published", "created_at"], unique=False
        )
        batch_op.drop_column("cover_media_id")
        batch_op.drop_column("source_url")
        batch_op.drop_column("visibility")
        batch_op.drop_column("pinned")
        batch_op.drop_column("deleted_at")
        batch_op.drop_column("published_at")

    with op.batch_alter_table("post_categories", schema=None) as batch_op:
        batch_op.drop_column("cover_image")
        batch_op.drop_column("visible")
        batch_op.drop_column("sort_order")

    with op.batch_alter_table("media", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_media_file_hash"))
        batch_op.drop_column("deleted_at")
        batch_op.drop_column("updated_at")
        batch_op.drop_column("alt_text")
        batch_op.drop_column("description")
        batch_op.drop_column("file_hash")
        batch_op.drop_column("original_name")

    with op.batch_alter_table("dex", schema=None) as batch_op:
        for key in ("ck_dex_rating", "ck_dex_progress", "ck_dex_dates"):
            batch_op.drop_constraint(key, type_="check")
        batch_op.drop_constraint("fk_dex_cover", type_="foreignkey")
        batch_op.drop_index(batch_op.f("ix_dex_cover_media_id"))
        batch_op.alter_column("rating", existing_type=sa.FLOAT(), nullable=False)
        batch_op.alter_column(
            "status",
            existing_type=sa.Enum(
                "planned", "in_progress", "paused", "completed", "dropped", name="dex_status_enum"
            ),
            type_=sa.VARCHAR(length=9),
            existing_nullable=False,
        )
        batch_op.drop_column("cover_media_id")
        batch_op.drop_column("private_note")
        batch_op.drop_column("source_url")
        batch_op.drop_column("country")
        batch_op.drop_column("platform")
        batch_op.drop_column("progress_unit")
        batch_op.drop_column("progress_total")
        batch_op.drop_column("progress")
        batch_op.drop_column("favorite")
        batch_op.drop_column("deleted_at")
        batch_op.drop_column("updated_at")

    with op.batch_alter_table("post_to_dex", schema=None) as batch_op:
        batch_op.drop_index("ix_post_to_dex_reverse")

    op.drop_table("post_to_dex")
    with op.batch_alter_table("post_revisions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_post_revisions_post_id"))

    op.drop_table("post_revisions")
    with op.batch_alter_table("dex_logs", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_dex_logs_dex_id"))

    op.drop_table("dex_logs")
    op.drop_table("site_settings")
