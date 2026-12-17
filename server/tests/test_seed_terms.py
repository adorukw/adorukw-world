import os
import sqlite3
import subprocess
import sys
from pathlib import Path


def test_seed_terms_is_additive(tmp_path):
    database = tmp_path / "terms.db"
    env = dict(
        os.environ,
        DATABASE_URL=f"sqlite+aiosqlite:///{database}",
        UPLOAD_DIR=str(tmp_path / "uploads"),
    )

    def run():
        subprocess.run(
            [sys.executable, "-m", "scripts.seed_terms"],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=True,
        )

    run()
    with sqlite3.connect(database) as db:
        tables = ("post_categories", "post_tags", "dex_genres", "media_tags")

        def snapshot():
            return {
                table: db.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
                for table in tables
            }

        original = snapshot()
        assert [len(rows) for rows in original.values()] == [8, 20, 24, 12]
        assert db.execute(
            "SELECT sort_order FROM post_categories ORDER BY sort_order"
        ).fetchall() == [(n,) for n in range(10, 81, 10)]
        for table in tables:
            assert (
                db.execute(
                    f"SELECT count(DISTINCT name), count(DISTINCT slug) FROM {table}"
                ).fetchone()
                == (len(original[table]),) * 2
            )
        # 同别名或同名称都应保留管理员的修改，删除的预设则可手动补回。
        db.execute("UPDATE post_categories SET name='自定义分类',visible=0 WHERE slug='tech'")
        db.execute("UPDATE post_tags SET slug='custom-vue',name='VUE' WHERE slug='vue'")
        db.execute("DELETE FROM media_tags WHERE slug='avatar'")
        db.commit()
        edited = snapshot()
        run()
        restored = snapshot()
        for table in tables[:-1]:
            assert restored[table] == edited[table]
        assert len(restored["media_tags"]) == len(original["media_tags"])
        assert db.execute("SELECT count(*) FROM media_tags WHERE slug='avatar'").fetchone() == (1,)
        run()
        assert snapshot() == restored
        for table in ("posts", "dex", "media", "site_settings"):
            assert db.execute(f"SELECT count(*) FROM {table}").fetchone() == (0,)
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert not (tmp_path / "uploads").exists()
