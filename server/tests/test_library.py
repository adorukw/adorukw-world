from io import BytesIO

from PIL import Image

API = "/api/v2"


def create(client, path, **values):
    response = client.post(API + path, json=values)
    assert response.status_code == 201, response.text
    return response.json()["data"]


def read(client, path):
    response = client.get(API + path)
    assert response.status_code == 200, response.text
    return response.json()["data"]


def test_library(client, guest):
    category = create(client, "/post-categories", name="随笔", slug="journal", sortOrder=-1)
    tag = create(client, "/post-tags", name="进度", slug="progress")
    post = create(
        client,
        "/posts",
        slug="journal",
        title="测试初稿",
        content="初稿",
        categoryId=category["id"],
        tagIds=[tag["id"]],
    )
    path = "/posts/" + post["id"]
    assert post["publishedAt"] is None
    assert guest.get(API + path + "/history").status_code == 401
    assert guest.get(API + "/posts?trash=true").status_code == 401
    assert not any(c["slug"] == "journal" for c in read(guest, "/post-categories"))
    for i in range(12):
        assert client.put(API + path, json={"content": str(i)}).status_code == 200
    history = read(client, path + "/history")
    assert len(history) == 10 and history[-1]["content"] == "1"
    assert client.post(API + path + "/history/" + history[-1]["id"] + "/restore").status_code == 204
    assert read(client, path)["content"] == "1"
    result = client.put(API + path, json={"published": True, "visibility": "private"}).json()[
        "data"
    ]
    assert result["publishedAt"]
    assert guest.get(API + "/posts/slug/journal").status_code == 404
    assert read(guest, "/search?q=测试初稿")["total"] == 0
    assert not any(t["slug"] == "progress" for t in read(guest, "/post-tags"))
    data = dict(
        category="book",
        coverImage="book.png",
        status="paused",
        title="记录",
        progress=2,
        progressTotal=5,
        startDate="2026-02-01",
    )
    baseline = read(guest, "/dex/stats")
    entry = create(client, "/dex", slug="record", privateNote="只给自己", favorite=True, **data)
    assert entry["rating"] is None
    dex = "/dex/" + entry["id"]
    assert client.put(API + dex, json={"progressTotal": 1}).status_code == 422
    assert client.put(API + dex, json={"finishDate": "2026-01-01"}).status_code == 422
    assert client.put(API + dex, json={"status": "playing"}).status_code == 422
    assert read(guest, "/dex/stats")["ratedCount"] == baseline["ratedCount"]
    assert client.put(API + dex, json={"rating": 0}).status_code == 200
    assert read(guest, "/dex/stats")["ratedCount"] == baseline["ratedCount"] + 1
    assert "privateNote" not in read(guest, "/dex/slug/record")
    assert "只给自己" not in guest.get(API + "/dex/archives").text
    assert client.put(API + path + "/dex", json={"dexIds": [entry["id"]]}).status_code == 204
    assert read(guest, "/dex/slug/record/posts") == []
    assert (
        client.put(API + path, json={"visibility": "public"}).json()["data"]["publishedAt"]
        == result["publishedAt"]
    )
    assert read(guest, "/post-categories")[0]["count"] == 1
    assert read(guest, "/dex/slug/record/posts")[0]["id"] == post["id"]
    assert read(guest, "/posts/slug/journal/dex")[0]["rating"] == 0
    log = create(client, dex + "/logs", logDate="2026-02-01", progress=1, content="第一章")
    assert read(guest, "/dex/slug/record/logs") == [log]
    for item in (path, dex):
        assert client.delete(API + item).status_code == 204
        assert read(guest, "/dex/slug/record/posts") == []
        assert read(guest, "/posts/slug/journal/dex") == []
        if item == dex:
            assert client.put(API + path + "/dex", json={"dexIds": []}).status_code == 204
        assert client.post(API + "/trash" + item + "/restore").status_code == 204
        assert len(read(guest, "/dex/slug/record/posts")) == 1
    assert client.delete(API + dex + "/logs/" + log["id"]).status_code == 204


def test_cover(client):
    image = BytesIO()
    Image.new("RGB", (5, 5)).save(image, "PNG")
    files = {"file": ("demo.png", image.getvalue(), "image/png")}
    url = API + "/media/upload?cover=true"
    first = client.post(url, files=files).json()["data"]
    second = client.post(url, files=files).json()["data"]
    assert first["filePath"] == second["filePath"] and second["reused"]
    media = read(client, "/media")["items"][0]
    assert media["originalName"] == "demo.png" and len(media["fileHash"]) == 64
    path = "/media/" + media["id"]
    assert client.put(API + path, json={"altText": "青色封面"}).status_code == 200
    entry = create(
        client,
        "/dex",
        slug="cover-game",
        title="作品",
        category="game",
        status="planned",
        coverImage=first["filePath"],
    )
    assert entry["coverAlt"] == "青色封面" and entry["coverMediaId"] == media["id"]
    assert read(client, "/dex/slug/cover-game")["coverAlt"] == "青色封面"
    assert (
        client.put(API + "/dex/" + entry["id"], json={"coverImage": "external.png"}).status_code
        == 200
    )
    category = create(
        client, "/post-categories", slug="cover", name="封面", coverImage=first["filePath"]
    )
    assert read(client, path + "/usage")["categories"] == 1
    assert client.delete(API + path).status_code == 409
    assert client.delete(API + "/post-categories/" + category["id"]).status_code == 204
    assert client.delete(API + path).status_code == 204
    assert client.post(url, files=files).status_code == 409
    assert client.post(API + "/trash" + path + "/restore").status_code == 204


def test_site_and_profile(client, guest):
    path = API + "/system/site"
    assert guest.put(path, json={}).status_code == 401
    assert client.put(path, json={"githubUrl": "javascript:alert(1)"}).status_code == 422
    data = {"siteName": "小站", "friends": [{"name": "示例", "url": "https://example.org"}]}
    assert client.put(path, json=data).status_code == 200
    assert read(guest, "/system/site")["friends"] == data["friends"]
    assert guest.put(API + "/auth/profile", json={}).status_code == 401
    result = client.put(API + "/auth/profile", json={"nickname": "旅行者"}).json()["data"]
    assert result["nickname"] == "旅行者" and result["updatedAt"]
