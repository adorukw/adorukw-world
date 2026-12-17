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
