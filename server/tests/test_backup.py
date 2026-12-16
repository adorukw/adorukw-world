import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

from scripts.backup import TABLES, validate
from scripts.import_all import read_manifest, stage_files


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
    run("scripts.export_all", "-o", exported)
    with ZipFile(exported) as archive:
        restored = json.loads(archive.read("manifest.json"))["data"]
        assert restored["medias"][0]["_tagIds"] == ["t"]
        assert archive.read("uploads/test.pdf") == b"pdf"
    (uploads / "test.pdf").write_bytes(b"changed")
    (uploads / "extra.txt").write_bytes(b"extra")
    run("scripts.import_all", exported, "--clear")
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
