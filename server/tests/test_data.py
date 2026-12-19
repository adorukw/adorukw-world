import io
import json
from zipfile import ZipFile

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app
from app.modules.backup.data import TABLES
from app.modules.media.storage import local_path

API = "/api/v2"
DATA = API + "/system/data"


@pytest.fixture
def isolated(client, tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/content.db")
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def setup():
        async with engine.begin() as connection:
            await connection.exec_driver_sql("PRAGMA foreign_keys=ON")
            await connection.run_sync(Base.metadata.create_all)

    async def database():
        async with sessions() as db:
            yield db

    client.portal.call(setup)
    app.dependency_overrides[get_db] = database
    try:
        yield client
    finally:
        del app.dependency_overrides[get_db]
        client.portal.call(engine.dispose)


def make_zip(data, extra=None, version="1.1"):
    package = io.BytesIO()
    with ZipFile(package, "w") as archive:
        archive.writestr("manifest.json", json.dumps(dict(version=version, data=data)))
        if extra:
            archive.writestr(extra, b"extra")
    return package.getvalue()


def upload(payload):
    return {"file": ("data.zip", payload, "application/zip")}


def test_admin_only(isolated, guest):
    def check(status):
        assert guest.get(DATA).status_code == status
        assert guest.get(DATA + "/export").status_code == status
        assert guest.post(DATA + "/preview", files=upload(b"bad")).status_code == status
        assert guest.post(DATA + "/import", files=upload(b"bad")).status_code == status
        assert (
            guest.post(
                DATA + "/clear", json={"scope": "all", "confirmation": "清空数据"}
            ).status_code
            == status
        )

    check(401)
    data = {"username": "backup-reader", "password": "test-account-only"}
    account = isolated.post(API + "/users", json=data).json()["data"]
    assert guest.post(API + "/auth/login", json=data).status_code == 200
    check(403)
    assert isolated.delete(API + "/users/" + account["id"]).status_code == 204
    assert (
        isolated.post(
            DATA + "/clear",
            headers={"X-Adoru-Request": ""},
            json={"scope": "all", "confirmation": "清空数据"},
        ).status_code
        == 403
    )


def test_data_roundtrip(isolated):
    client = isolated

    def create(path, **fields):
        result = client.post(API + path, json=fields)
        assert result.status_code == 201, result.text
        return result.json()["data"]

    def counts():
        return client.get(DATA).json()["data"]

    category = create("/post-categories", name="测试分类", slug="data")
    create("/post-tags", name="测试标签", slug="test")
    create("/media-tags", name="封面", slug="cover")
    create("/dex-genres", name="冒险", slug="adventure")
    assert client.put(API + "/system/site", json={"siteName": "备份站点"}).status_code == 200
    image = client.post(
        API + "/media/upload?cover=true", files={"file": ("cover.png", b"picture", "image/png")}
    ).json()["data"]
    path = local_path(image["filePath"])
    post = create(
        "/posts",
        title="原文",
        slug="original",
        content="正文",
        categoryId=category["id"],
        coverImage=image["filePath"],
    )
    dex = create(
        "/dex",
        title="游戏",
        slug="game",
        category="game",
        status="planned",
        coverImage=image["filePath"],
        rating=0,
        privateNote="备注",
    )
    pid = API + "/posts/" + post["id"]
    assert client.put(pid, json={"title": "修改"}).status_code == 200
    assert client.put(pid + "/dex", json={"dexIds": [dex["id"]]}).status_code == 204
    create("/dex/" + dex["id"] + "/logs", logDate="2026-01-02", content="日志")
    assert client.delete(pid).status_code == 204
    before = counts()
    assert before == dict.fromkeys(TABLES, 1)
    response = client.get(DATA + "/export")
    assert response.status_code == 200 and response.headers["content-type"] == "application/zip"
    assert "no-store" in response.headers["cache-control"]
    with ZipFile(io.BytesIO(response.content)) as package:
        assert len(package.namelist()) == 2
        manifest = json.loads(package.read("manifest.json"))
        assert set(manifest["data"]) == set(TABLES)
        assert manifest["data"]["posts"][0]["_dexIds"] == [dex["id"]]
        assert manifest["data"]["posts"][0]["deleted_at"]
    files = upload(response.content)
    result = client.post(DATA + "/preview", files=files)
    assert result.status_code == 200, result.text
    preview = result.json()["data"]
    assert preview["counts"] == before and preview["files"] == 1
    form = {"mode": "append", "digest": preview["digest"]}
    assert client.post(DATA + "/import", files=files, data=form).status_code == 409
    form["mode"] = "replace"
    assert client.post(DATA + "/import", files=files, data=form).status_code == 422
    form["confirmation"] = "覆盖导入"
    assert (
        client.post(DATA + "/import", files=files, data={**form, "digest": "0" * 64}).status_code
        == 409
    )
    assert (
        client.post(DATA + "/clear", json={"scope": "all", "confirmation": "清空"}).status_code
        == 422
    )
    assert counts() == before
    assert (
        client.post(
            DATA + "/clear", json={"scope": "content", "confirmation": "清空数据"}
        ).status_code
        == 204
    )
    current = counts()
    assert current["siteSettings"] == current["postCategories"] == current["mediaTags"] == 1
    assert not any(current[k] for k in ("posts", "dexs", "medias", "postRevisions", "dexLogs"))
    assert path.read_bytes() == b"picture"
    path.write_bytes(b"changed")
    result = client.post(DATA + "/import", files=files, data=form)
    assert result.status_code == 204, result.text
    assert counts() == before and path.read_bytes() == b"picture"
    assert client.get(API + "/posts?trash=true").json()["data"]["items"][0]["title"] == "修改"
    assert (
        client.post(DATA + "/clear", json={"scope": "all", "confirmation": "清空数据"}).status_code
        == 204
    )
    assert not any(counts().values())
    assert path.exists()
    assert client.get(API + "/auth/session").json()["data"]["user"]["role"] == "admin"
    path.write_bytes(b"unrelated")
    assert (
        client.post(DATA + "/import", files=files, data={**form, "mode": "append"}).status_code
        == 409
    )
    assert not any(counts().values()) and path.read_bytes() == b"unrelated"
    path.write_bytes(b"picture")
    assert (
        client.post(DATA + "/import", files=files, data={**form, "mode": "append"}).status_code
        == 204
    )
    assert counts() == before and path.read_bytes() == b"picture"


def test_invalid_archive_cannot_clear(isolated):
    empty = {k: [] for k in TABLES}
    isolated.post(API + "/post-tags", json={"slug": "keep", "name": "保留"})
    for bad in (
        b"bad",
        make_zip({}),
        make_zip(empty, "uploads/../bad.png"),
        make_zip(empty, "uploads/excess.png"),
        make_zip(
            {
                **empty,
                "siteSettings": [{"id": "site", "config": {"github_url": "javascript:void(0)"}}],
            }
        ),
    ):
        assert isolated.post(DATA + "/preview", files=upload(bad)).status_code == 422
        result = isolated.post(
            DATA + "/import",
            files=upload(bad),
            data={"mode": "replace", "digest": "0" * 64, "confirmation": "覆盖导入"},
        )
        assert result.status_code == 422
    assert isolated.get(DATA).json()["data"]["postTags"] == 1


def test_legacy_needs_confirmation_for_missing_files(isolated):
    legacy = {key: [] for key in TABLES if key not in {"postRevisions", "dexLogs", "siteSettings"}}
    legacy["dexs"] = [
        dict(
            id="old",
            title="作品",
            slug="old game",
            year=0,
            rating=-1,
            start_date="2026-06-06",
            finish_date="",
            status="playing",
            category="game",
            cover_image="/adoru-world/uploads/lost.jpg",
        )
    ]
    files = upload(make_zip(legacy, version="1.0"))
    preview = isolated.post(DATA + "/preview", files=files).json()["data"]
    assert preview["missingFiles"] == 1
    form = {"mode": "append", "digest": preview["digest"]}
    assert isolated.post(DATA + "/import", data=form, files=files).status_code == 422
    assert isolated.get(DATA).json()["data"]["dexs"] == 0
    result = isolated.post(DATA + "/import", data={**form, "allowMissing": "true"}, files=files)
    assert result.status_code == 204, result.text
    row = isolated.get(API + "/dex/slug/old-game").json()["data"]
    assert row["year"] is None and row["rating"] is None and row["status"] == "in_progress"
    assert row["startDate"] == "2026-06-06" and row["finishDate"] is None
    exported = isolated.get(DATA + "/export")
    assert exported.headers["x-missing-files"] == "1"
    preview = isolated.post(DATA + "/preview", files=upload(exported.content)).json()["data"]
    assert preview["counts"]["dexs"] == preview["missingFiles"] == 1


def test_failed_replacement_rolls_back(isolated):
    isolated.post(API + "/post-tags", json={"name": "保留", "slug": "keep"})
    data = {key: [] for key in TABLES}
    data["postTags"] = [dict(id="a", name="甲", slug="same"), dict(id="b", name="乙", slug="same")]
    files = upload(make_zip(data))
    preview = isolated.post(DATA + "/preview", files=files).json()["data"]
    form = {"mode": "replace", "confirmation": "覆盖导入", "digest": preview["digest"]}
    assert isolated.post(DATA + "/import", files=files, data=form).status_code == 409
    assert [row["slug"] for row in isolated.get(API + "/post-tags").json()["data"]] == ["keep"]


def test_dex_category_fields_and_backup(isolated, guest):
    url = API + "/dex"
    row = dict(
        slug="orbit",
        title="星球",
        category="game",
        coverImage="https://example.org/g.jpg",
        status="completed",
        details={"hours": 2.5, "clears": 0, "achievements": 100},
        privateNote="私密",
    )
    for bad in ({"hours": -1}, {"achievements": 101}, {"pages": 4}, {"clears": 1.5}):
        assert isolated.post(url, json={**row, "details": bad}).status_code == 422
    created = isolated.post(url, json=row).json()["data"]
    public = guest.get(url + "/slug/orbit").json()["data"]
    assert public["details"] == row["details"] and "privateNote" not in public
    assert isolated.get(url + "?q=星").json()["data"]["total"] == 1
    item = url + "/" + created["id"]
    assert isolated.put(item, json={"favorite": True}).json()["data"]["details"] == row["details"]
    assert isolated.put(item, json={"details": {"album": "x"}}).status_code == 422
    assert isolated.put(item, json={"category": "book"}).json()["data"]["details"] == {}
    assert isolated.put(item, json={"details": {"pages": 22}}).status_code == 200
    export = isolated.get(DATA + "/export")
    assert isolated.post(DATA + "/preview", files=upload(export.content)).status_code == 200
    with ZipFile(io.BytesIO(export.content)) as package:
        rows = json.loads(package.read("manifest.json"))["data"]
    assert rows["dexs"][0].pop("details") == {"pages": 22}
    assert isolated.post(DATA + "/preview", files=upload(make_zip(rows))).status_code == 200
    rows["dexs"][0]["details"] = {"minutes": -1}
    assert isolated.post(DATA + "/preview", files=upload(make_zip(rows))).status_code == 422


def test_public_summaries_and_search_snippets(isolated, guest):
    category = isolated.post(
        API + "/post-categories", json={"name": "随笔", "slug": "notes"}
    ).json()["data"]
    for slug in ["shown", "draft", "hidden"]:
        post = dict(
            slug=slug,
            title=slug,
            categoryId=category["id"],
            content="字" * 650 + "松果",
            published=slug != "draft",
            visibility="private" if slug == "hidden" else "public",
        )
        assert isolated.post(API + "/posts", json=post).status_code == 201
    rows = guest.get(API + "/posts/summaries").json()["data"]
    assert [row["slug"] for row in rows] == ["shown"] and "content" not in rows[0]
    assert guest.get(API + "/posts?q=松果").json()["data"]["total"] == 1
    assert isolated.get(API + "/posts?q=松果").json()["data"]["total"] == 3
    response = isolated.get(API + "/search?q=松果").json()["data"]
    assert response["total"] == 1 and "松果" in response["items"][0]["description"]


def test_media_quarantine(isolated, guest):
    from app.core.config import UPLOAD_DIR

    url = API + "/media/audit"
    assert guest.get(url).status_code == 401
    path = UPLOAD_DIR / "orphan-unique.png"
    path.write_bytes(b"first")
    row = next(
        row for row in isolated.get(url).json()["data"]["orphans"] if row["path"] == path.name
    )
    move = {"path": row["path"], "checksum": row["checksum"]}
    path.write_bytes(b"changed")
    assert isolated.post(url + "/move", json=move).status_code == 409
    path.write_bytes(b"first")
    assert isolated.post(url + "/move", json=move).status_code == 204
    assert not path.exists()
    saved = next(p for p in isolated.get(url).json()["data"]["isolated"] if p.endswith(path.name))
    assert (
        isolated.post(url + "/move", json={"restore": True, "path": "../other"}).status_code == 422
    )
    assert isolated.post(url + "/move", json={"restore": True, "path": saved}).status_code == 204
    assert path.read_bytes() == b"first"


def test_inline_attachments_and_thumbnails(isolated, guest):
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (480, 320), "green").save(buf, "PNG")
    url = API + "/media"
    image = isolated.post(
        url + "/upload?cover=true", files={"file": ("test.png", buf.getvalue(), "image/png")}
    ).json()["data"]
    item = isolated.get(url + "?q=test.png").json()["data"]["items"][0]
    target = url + "/" + item["id"]
    assert guest.get(target + "/thumbnail").status_code == 401
    response = isolated.get(target + "/thumbnail")
    assert response.headers["content-type"] == "image/webp"
    assert max(Image.open(io.BytesIO(response.content)).size) == 256
    category = isolated.post(
        API + "/post-categories", json={"name": "图片", "slug": "images"}
    ).json()["data"]
    img = image["filePath"]
    assert (
        isolated.post(
            API + "/posts",
            json=dict(
                title="图片", categoryId=category["id"], slug="inline", content=f"![image]({img})"
            ),
        ).status_code
        == 201
    )
    assert isolated.get(target + "/usage").json()["data"]["inline"] == 1
    assert isolated.delete(target).status_code == 409
    audit = isolated.get(url + "/audit").json()["data"]
    assert any(name.endswith(local_path(img).name) for name in audit["inline"])


def test_independent_backup_limit(isolated, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "max_upload_bytes", 1)
    export = isolated.get(DATA + "/export")
    assert isolated.post(DATA + "/preview", files=upload(export.content)).status_code == 200
    monkeypatch.setattr(settings, "max_backup_bytes", 1)
    assert isolated.get(DATA + "/export").headers["X-Backup-CLI"] == "1"
    assert isolated.post(DATA + "/preview", files=upload(export.content)).status_code == 413


def test_optional_answer_requires_admin(isolated, guest, monkeypatch):
    from app.core.config import settings
    from app.modules.library import assistant

    payload = {"question": "在哪里？", "sources": ["记录：山上。"]}
    url = API + "/knowledge/ask"
    monkeypatch.setattr(settings, "ai_url", "")
    assert guest.post(url, json=payload).status_code == 401
    assert isolated.post(url, json=payload).status_code == 503

    def fake(req, timeout):
        assert timeout == 25
        body = json.loads(req.data)
        assert json.loads(body["messages"][1]["content"])["资料"] == {"1": payload["sources"][0]}
        return io.BytesIO(json.dumps({"choices": [{"message": {"content": "山上 [1]"}}]}).encode())

    monkeypatch.setattr(assistant, "urlopen", fake)
    monkeypatch.setattr(settings, "ai_model", "test")
    monkeypatch.setattr(settings, "ai_url", "http://127.0.0.1/test")
    assert isolated.post(url, json=payload).json()["data"]["text"] == "山上 [1]"
