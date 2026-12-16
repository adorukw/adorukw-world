import pytest
from sqlalchemy import event

from app.core.database import engine

V2 = "/api/v2"


def create(client, path, **data):
    result = client.post(V2 + path, json=data)
    assert result.status_code == 201, result.text
    return result.json()["data"]


def test_contracts(client):
    doc = client.get("/openapi.json").json()
    assert doc["paths"]["/api/v1/posts"]["get"]["deprecated"]
    assert "422" in doc["paths"][V2 + "/posts"]["post"]["responses"]
    assert "launchDate" in client.get(V2 + "/system/info").json()["data"]
    assert "launch_date" in client.get("/api/v1/system/info").json()
    assert isinstance(client.get("/api/v1/posts").json(), list)
    assert client.get(V2 + "/posts/missing").json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize(
    "url",
    [
        "/posts?skip=-1",
        "/dex?limit=101",
        "/media?limit=0",
        "/dex?status=no",
        "/posts?sort=no",
        "/media?order=other",
        "/search?q=,，",
        "/search?q=test&type=other",
    ],
)
def test_bad_query(client, url):
    result = client.get(V2 + url)
    assert result.status_code == 422
    assert result.json()["error"]["code"] == "UNPROCESSABLE_ENTITY"
    assert result.json()["error"]["details"]


def test_post_lifecycle(client):
    category = create(client, "/post-categories", slug="test", name="测试", color="#ff0099")
    tags = [create(client, "/post-tags", slug=slug, name=slug)["id"] for slug in ("alpha", "bravo")]
    data = dict(
        title="新文章",
        slug="first",
        categoryId=category["id"],
        content="新内容",
        published=True,
        tagIds=tags,
    )
    post = create(client, "/posts", **data)
    create(client, "/posts", **{**data, "slug": "unpublished", "published": False})
    assert client.post(V2 + "/posts", json=data).status_code == 409
    assert client.delete(V2 + "/post-categories/" + category["id"]).status_code == 409
    assert client.get(V2 + "/posts?tag=alpha&published=true").json()["data"]["total"] == 1
    assert client.get(V2 + "/posts/stats").json()["data"] == {"posts": 1, "words": 3, "views": 0}
    view = client.get(V2 + "/posts/slug/first").json()["data"]
    assert view["views"] == 1 and view["updatedAt"].rstrip("Z") == post["updatedAt"].rstrip("Z")
    assert "content" not in client.get(V2 + "/posts/archives").json()["data"][0]["posts"][0]
    hits = client.get(V2 + "/search?q=alpha，bravo").json()["data"]
    assert hits["total"] == 1 and hits["items"][0]["matchedFields"] == ["tags"]
    url = V2 + "/posts/" + post["id"]
    assert client.put(url, json={"categoryId": "bad"}).status_code == 422
    assert client.put(url, json={"title": None}).status_code == 422
    updated = client.put(url, json={"content": "", "tagIds": []}).json()["data"]
    assert updated["tags"] == [] and updated["wordCount"] == updated["readingTime"] == 0
    assert client.get("/api/v1/post_tags").json()[0]["count"] == 1
    assert client.delete(url).content == b""


def test_dex_related_and_summary(client):
    genre = create(client, "/dex-genres", name="冒险", slug="adventure")
    data = dict(
        title="冒险",
        category="game",
        status="completed",
        coverImage="cover.png",
        genreIds=[genre["id"]],
    )
    first = create(client, "/dex", **data, slug="a", rating=4)
    second = create(client, "/dex", **data, slug="b", rating=10)
    assert client.get("/api/v1/dexs/slug/a/related").json() == [second]
    page = client.get(V2 + "/dex?sort=rating&order=desc&limit=1").json()["data"]
    assert page["total"] == 2 and page["items"] == [second]
    assert client.get(V2 + "/dex/stats").json()["data"]["averageRating"] == 7
    path = V2 + "/dex/" + first["id"]
    assert client.put(path, json={"summary": "梗概"}).json()["data"]["summary"] == "梗概"
    assert client.put(path, json={"genreIds": ["bad"]}).status_code == 422
    assert client.put(path, json={"rating": 11}).status_code == 422
    assert client.put(path, json={"category": "bad"}).status_code == 422
    assert client.get(V2 + "/search?q=冒险&limit=1&skip=1").json()["data"]["total"] == 2


def test_media(client):
    assert client.post(V2 + "/media/upload", files={"file": ("x.xyz", b"x")}).status_code == 415
    upload = client.post(V2 + "/media/upload", files={"file": ("x.pdf", b"abc", "application/pdf")})
    assert upload.status_code == 201
    info = upload.json()["data"]
    assert client.get(info["filePath"].removeprefix("/adoru-world")).content == b"abc"
    row = create(
        client,
        "/media",
        title="书",
        slug="book",
        **{k: info[k] for k in ("filePath", "fileSize", "mimeType", "mediaType")},
    )
    assert client.get("/api/v1/medias/slug/book").json() == row
    assert client.get(V2 + "/media?media_type=image").json()["data"]["total"] == 0
    assert client.get(V2 + "/search?q=%25").json()["data"]["total"] == 0
    assert client.delete(V2 + "/media/" + row["id"]).status_code == 204


def test_constant_query_count(client):
    for i in range(5):
        create(client, "/post-categories", name=str(i), slug=str(i))
    queries = []

    def record(conn, cursor, stmt, *args):
        if stmt.lstrip().upper().startswith("SELECT"):
            queries.append(stmt)

    event.listen(engine.sync_engine, "before_cursor_execute", record)
    try:
        for path in ("/post-categories", "/post-tags", "/posts/stats", "/dex/stats"):
            queries.clear()
            assert client.get(V2 + path).status_code == 200
            assert len(queries) == 1
    finally:
        event.remove(engine.sync_engine, "before_cursor_execute", record)


def test_flags(monkeypatch, client):
    from app.core.config import settings
    from app.main import create_app

    monkeypatch.setattr(settings, "legacy_api", False)
    assert not any(p.startswith("/api/v1/") for p in create_app().openapi()["paths"])
    monkeypatch.setattr(settings, "uploads", False)
    assert client.post(V2 + "/media/upload", files={"file": ("x.png", b"x")}).status_code == 403


def test_invalid_relationships_and_cleanup(client):
    term = create(client, "/media-tags", name="标签", slug="test")
    assert client.delete(V2 + "/media-tags/" + term["id"]).status_code == 204
    category = create(client, "/post-categories", slug="unused", name="空分类")
    assert client.delete(V2 + "/post-categories/" + category["id"]).status_code == 204
    assert client.post(V2 + "/dex", json={"title": " ", "bad": "value"}).status_code == 422


def test_search_across_thousand_results(client):
    from sqlalchemy import create_engine, insert

    from app.modules import Media

    connection = create_engine(engine.url.set(drivername="sqlite"))
    try:
        with connection.begin() as db:
            db.execute(
                insert(Media),
                [
                    dict(
                        title="分页专项",
                        slug=f"bulk-{i}",
                        file_path=f"/uploads/{i}.pdf",
                        file_size=1,
                        mime_type="application/pdf",
                        media_type="book",
                        extension=".pdf",
                    )
                    for i in range(1001)
                ],
            )
        page = client.get(V2 + "/search?q=分页专项&skip=1000&limit=10").json()["data"]
        assert page["total"] == 1001 and len(page["items"]) == 1
    finally:
        with connection.begin() as db:
            db.execute(Media.__table__.delete().where(Media.title == "分页专项"))
        connection.dispose()
