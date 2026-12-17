import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

from app.modules.backup.archive import read_manifest, stage_files
from app.modules.backup.data import TABLES, validate


def test_invalid_archive(tmp_path):
    data = {key: [] for key in TABLES}
    path = tmp_path / "invalid.zip"
    with ZipFile(path, "w") as archive:
        archive.writestr("manifest.json", json.dumps({"version": "1.0", "data": data}))
        archive.writestr("uploads/../outside.txt", "do not extract")
    with ZipFile(path) as archive, pytest.raises(ValueError):
        read_manifest(archive)
    data["posts"].append({"id": "missing", "category_id": "none"})
    with pytest.raises(ValueError):
        validate(data)


def test_restore_files_on_failure(tmp_path):
    target = tmp_path / "file"
    target.write_text("old")
    path = tmp_path / "test.zip"
    with ZipFile(path, "w") as archive:
        archive.writestr("uploads/file", "new")
    with ZipFile(path) as archive, pytest.raises(RuntimeError):
        with stage_files(archive, {target: archive.infolist()[0]}):
            assert target.read_text() == "new"
            raise RuntimeError("commit failed")
    assert target.read_text() == "old"


def test_migrate_import_and_export(tmp_path):
    database = tmp_path / "test.db"
    uploads = tmp_path / "uploads"
    env = dict(os.environ, DATABASE_URL=f"sqlite+aiosqlite:///{database}", UPLOAD_DIR=str(uploads))

    def run(*args):
        subprocess.run(
            [sys.executable, "-m", *args],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=True,
        )

    source = tmp_path / "source.zip"
    exported = tmp_path / "exported.zip"
    data = {key: [] for key in TABLES}
    data["postCategories"] = [dict(id="c", name="分类", slug="category")]
    data["posts"] = [
        dict(
            id="p",
            title="游记",
            slug="journal",
            content="正文",
            category_id="c",
            created_at="2020-01-02T03:04:05",
            published=True,
        )
    ]
    data["dexs"] = [
        dict(
            id="d",
            title="图鉴",
            slug="game",
            cover_image="game.png",
            category="game",
            status="playing",
            rating=0,
        )
    ]
    data["mediaTags"] = [dict(id="t", name="书籍", slug="books")]
    data["medias"] = [
        dict(
            id="m",
            title="测试",
            slug="book",
            file_path="/adoru-world/uploads/test.pdf",
            file_size=3,
            mime_type="application/pdf",
            media_type="book",
            extension=".pdf",
            _tagIds=["t"],
        )
    ]
    with ZipFile(source, "w") as archive:
        archive.writestr("manifest.json", json.dumps({"version": "1.0", "data": data}))
        archive.writestr("uploads/test.pdf", b"pdf")

    run("scripts.import_all", source, "--dry-run")
    assert not database.exists() and not uploads.exists()
    run("scripts.import_all", source)
    run("alembic", "check")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT status,rating FROM dex").fetchone() == ("in_progress", None)
        assert db.execute("SELECT published_at=created_at FROM posts").fetchone() == (1,)
        db.executescript("""
            UPDATE dex SET rating=0, private_note='私人备注';
            INSERT INTO post_to_dex VALUES ('p','d');
            INSERT INTO post_revisions (id,post_id,title,content,created_at) VALUES ('r','p','旧稿','旧正文',CURRENT_TIMESTAMP);
            INSERT INTO dex_logs (id,dex_id,log_date,content,created_at) VALUES ('l','d','2026-01-01','日志',CURRENT_TIMESTAMP);
            INSERT INTO site_settings VALUES ('site','{"site_name":"小站"}');
            UPDATE posts SET deleted_at=CURRENT_TIMESTAMP;
        """)
    run("scripts.export_all", "-o", exported)
    with ZipFile(exported) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["version"] == "1.1"
        restored = manifest["data"]
        assert restored["posts"][0]["_dexIds"] == ["d"]
        assert restored["posts"][0]["deleted_at"]
        assert restored["medias"][0]["_tagIds"] == ["t"]
        assert archive.read("uploads/test.pdf") == b"pdf"
    (uploads / "test.pdf").write_bytes(b"changed")
    (uploads / "extra.txt").write_bytes(b"extra")
    run("scripts.import_all", exported, "--clear")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT * FROM post_to_dex").fetchall() == [("p", "d")]
        assert db.execute("SELECT content FROM post_revisions").fetchone() == ("旧正文",)
        assert db.execute("SELECT content FROM dex_logs").fetchone() == ("日志",)
        assert db.execute("SELECT rating, private_note FROM dex").fetchone() == (0, "私人备注")
        assert db.execute("SELECT deleted_at IS NOT NULL FROM posts").fetchone() == (1,)
        assert (
            json.loads(db.execute("SELECT config FROM site_settings").fetchone()[0])["site_name"]
            == "小站"
        )
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert (uploads / "test.pdf").read_bytes() == b"pdf"
    assert (uploads / "extra.txt").read_bytes() == b"extra"


def test_seed_only_on_empty_database(tmp_path):
    database = tmp_path / "sample.db"
    uploads = tmp_path / "uploads"
    env = dict(os.environ, DATABASE_URL=f"sqlite+aiosqlite:///{database}", UPLOAD_DIR=str(uploads))
    command = [sys.executable, "-m", "scripts.seed_data"]
    root = Path(__file__).resolve().parents[1]
    subprocess.run(command, cwd=root, env=env, check=True)
    result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
    assert result.returncode and "仅适用于空库" in result.stderr
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT count(*) FROM media").fetchone()[0] == 30
        assert db.execute("SELECT count(*) FROM dex").fetchone()[0] == 700
        assert db.execute("SELECT count(*) FROM posts").fetchone()[0] == 100
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert len(list(uploads.rglob("*.*"))) == 30
