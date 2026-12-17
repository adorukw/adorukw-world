from time import time

from app.modules.auth import store
from app.modules.auth.deps import COOKIE
from app.modules.auth.security import digest

API = "/api/v2"
AUTH = API + "/auth"
USERS = API + "/users"


def test_setup_closed_and_write_header(client, guest):
    assert guest.get(AUTH + "/session").json()["data"] == {"user": None, "needsSetup": False}
    data = {"username": "tester", "password": "only-for-unit-tests"}
    assert guest.post(AUTH + "/setup", json={**data, "code": "another"}).status_code == 409
    assert (
        guest.post(AUTH + "/login", json=data, headers={"X-Adoru-Request": ""}).status_code == 403
    )
    assert client.delete(API + "/dex/missing", headers={"X-Adoru-Request": ""}).status_code == 403
    assert client.get(AUTH + "/session").headers["cache-control"] == "private, no-store"


def test_guest_cannot_manage_any_resource(guest):
    for path in (
        "posts",
        "post-categories",
        "post-tags",
        "dex",
        "dex-genres",
        "media",
        "media-tags",
        "users",
    ):
        url = API + "/" + path
        assert guest.post(url, json={}).status_code == 401
        assert guest.put(url + "/missing", json={}).status_code == 401
        assert guest.delete(url + "/missing").status_code == 401
    for path in (
        "users",
        "media",
        "dex",
        "posts?published=false",
        "posts/some-id",
        "search?q=x&type=media",
    ):
        assert guest.get(API + "/" + path).status_code == 401
    assert guest.post(API + "/media/upload", files={"file": ("x.pdf", b"x")}).status_code == 401
    for path in (
        "posts",
        "posts/archives",
        "dex/archives",
        "posts/stats",
        "post-categories",
        "post-tags",
        "search?q=x",
    ):
        assert guest.get(API + "/" + path).status_code == 200


def test_drafts_are_private(client, guest):
    category = client.post(
        API + "/post-categories", json={"name": "测试草稿", "slug": "draft-category"}
    ).json()["data"]
    post = client.post(
        API + "/posts",
        json={
            "categoryId": category["id"],
            "title": "private-note",
            "slug": "private-note",
            "content": "secret-article",
            "published": False,
        },
    ).json()["data"]
    assert guest.get(API + "/posts?category=draft-category").json()["data"]["items"] == []
    assert guest.get(API + "/search?q=secret-article").json()["data"]["total"] == 0
    path = API + "/posts/slug/private-note"
    assert guest.get(path).status_code == 404
    assert guest.get(path + "/related").status_code == 404
    assert client.get(API + "/posts/" + post["id"]).json()["data"]["views"] == 0
    assert client.delete(API + "/posts/" + post["id"]).status_code == 204
    assert client.delete(API + "/post-categories/" + category["id"]).status_code == 409


def test_roles_revocation_and_password(client, guest):
    data = {"username": "reader", "password": "only-for-reader"}
    created = client.post(USERS, json=data)
    assert created.status_code == 201
    info = created.json()["data"]
    assert {"id", "username", "role", "active", "createdAt", "nickname"} <= set(info)
    assert "passwordHash" not in info and "password" not in info
    url = USERS + "/" + info["id"]
    assert client.post(USERS, json=data).status_code == 409
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    assert guest.get(USERS).status_code == 403
    assert guest.post(API + "/posts", json={}).status_code == 403
    assert guest.put(url, json={"role": "admin"}).status_code == 403
    assert client.put(url, json={"role": "admin"}).status_code == 200
    assert guest.get(USERS).status_code == 401
    assert guest.post(AUTH + "/login", json=data).json()["data"]["role"] == "admin"
    assert guest.get(USERS).status_code == 200
    assert guest.delete(url).status_code == 409
    assert guest.put(url, json={"active": False}).status_code == 409
    assert client.put(url, json={"active": False}).status_code == 200
    assert guest.get(USERS).status_code == 401
    assert guest.post(AUTH + "/login", json=data).status_code == 401
    assert client.put(url, json={"active": True, "password": "reset-password"}).status_code == 200
    assert guest.post(AUTH + "/login", json=data).status_code == 401
    data["password"] = "reset-password"
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    change = {"currentPassword": "reset-password", "password": "new-password-123"}
    assert guest.put(AUTH + "/password", json=change).status_code == 204
    assert guest.get(USERS).status_code == 401
    data["password"] = change["password"]
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    assert client.delete(url).status_code == 204
    assert guest.get(USERS).status_code == 401


def test_password_unicode_and_boundaries(client, guest):
    data = {"username": "unicode", "password": " 中#😀'&! "}
    for invalid in ("😀" * 7, "!" * 129, " " * 8):
        response = client.post(USERS, json={**data, "password": invalid})
        assert response.status_code == 422
        assert invalid not in response.text
    created = client.post(USERS, json=data)
    assert created.status_code == 201
    url = USERS + "/" + created.json()["data"]["id"]
    trimmed = {**data, "password": data["password"].strip()}
    assert guest.post(AUTH + "/login", json=trimmed).status_code == 401
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    change = {"currentPassword": data["password"], "password": "😀" * 128}
    assert guest.put(AUTH + "/password", json=change).status_code == 204
    data["password"] = change["password"]
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    data["password"] = "！@#$%^&*"
    assert client.put(url, json={"password": data["password"]}).status_code == 200
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    assert client.delete(url).status_code == 204


def test_tokens_expire_and_logout(client, guest):
    data = {"username": "tester", "password": "only-for-unit-tests"}
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    token = guest.cookies[COOKIE]
    assert guest.post(AUTH + "/logout").status_code == 204
    assert store.current(token) is None
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    token = guest.cookies[COOKIE]
    with store.connect(write=True) as db:
        db.execute("UPDATE sessions SET expires=? WHERE digest=?", (int(time()) - 1, digest(token)))
    assert guest.get(USERS).status_code == 401
    assert client.get(USERS).status_code == 200


def test_local_recovery_is_restricted_to_admin(client, guest):
    import pytest

    from app.common.errors import DomainError
    from scripts.reset_admin_password import reset

    data = {"username": "recovery", "password": "example-password"}
    user = client.post(USERS, json=data).json()["data"]
    url = USERS + "/" + user["id"]
    with pytest.raises(DomainError):
        reset(data["username"], "password-after-reset")
    assert client.put(url, json={"role": "admin"}).status_code == 200
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    reset(data["username"], "恢复&!🌟+中文")
    assert guest.get(USERS).status_code == 401
    assert guest.post(AUTH + "/login", json=data).status_code == 401
    data["password"] = "恢复&!🌟+中文"
    assert guest.post(AUTH + "/login", json=data).status_code == 200
    assert client.delete(url).status_code == 204


def test_initial_code_required(guest, monkeypatch, tmp_path):
    monkeypatch.setattr(store, "AUTH_DIR", tmp_path)
    monkeypatch.setattr(store, "DATABASE", tmp_path / "accounts.db")
    monkeypatch.setattr(store, "SETUP_FILE", tmp_path / "setup-code")
    store.initialize()
    assert guest.get(AUTH + "/session").json()["data"]["needsSetup"]
    data = {"username": "first", "password": "初始🔑@#?!+", "code": "invalid"}
    assert guest.post(AUTH + "/setup", json=data).status_code == 403
    data["code"] = store.SETUP_FILE.read_text().strip()
    assert guest.post(AUTH + "/setup", json={**data, "password": "short"}).status_code == 422
    assert guest.post(AUTH + "/setup", json=data).status_code == 201
    assert not store.SETUP_FILE.exists()
    assert guest.post(AUTH + "/setup", json=data).status_code == 409


def test_login_throttle(guest, monkeypatch):
    from app.modules.auth import security

    monkeypatch.setattr(security, "MAX_ATTEMPTS", 1)
    data = {"username": "unknown", "password": "not-the-password"}
    assert guest.post(AUTH + "/login", json=data).status_code == 401
    assert guest.post(AUTH + "/login", json=data).status_code == 429
