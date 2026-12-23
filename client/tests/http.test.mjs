import test from "node:test";
import assert from "node:assert/strict";
import { createRequest, queryString, ApiError } from "../src/shared/api/http.ts";

test("下载 ZIP 原样保留二进制数据，下载失败仍解析接口错误", async () => {
  const body = Uint8Array.of(80, 75, 3, 4, 255);
  const download = createRequest("", async () => new Response(body, {
    headers: { "Content-Type": "application/zip", "X-Missing-Files": "2" },
  }));
  const file = await download("/system/data/export");
  assert.equal(file.headers.get("X-Missing-Files"), "2");
  assert.deepEqual(new Uint8Array(await file.arrayBuffer()), body);
  const fail = createRequest("", async () => Response.json({ error: { message: "媒体缺失" } }, {status: 409}));
  await assert.rejects(fail("/system/data/export"), {message: "媒体缺失"});
});

test("保留 0 和 false，路径参数编码只执行一次", () => {
  assert.equal(queryString({ skip: 0, published: false, q: "a&b", tag: "", sort: undefined }),
    "?skip=0&published=false&q=a%26b");
  assert.equal(queryString(), "");
});

test("统一处理 JSON、上传与无内容响应", async () => {
  const request = createRequest("/api/v2", async (url, { headers, body }) => {
    if (body instanceof FormData) {
      assert.equal(headers.has("Content-Type"), false);
      return new Response(null, { status: 204 });
    }
    assert.equal(url, "/api/v2/posts");
    assert.equal(headers.get("Content-Type"), "application/json");
    return Response.json({ data: { id: 1 } }, { status: 201 });
  });
  assert.deepEqual(await request("/posts", { method: "POST", body: "{}" }), { id: 1 });
  assert.equal(await request("/media/upload", { body: new FormData() }), undefined);
});

test("保留 HTTP 状态、错误码和字段信息，拒绝无效响应", async () => {
  const request = createRequest("", async () => Response.json({
    error: { code: "INVALID", details: [{ field: "body.title", message: "必填" }] },
  }, {status: 422}));
  await assert.rejects(request(""), e => e instanceof ApiError && e.status === 422 &&
    e.code === "INVALID" && e.message === "body.title 必填");
  await assert.rejects(createRequest("", async () => new Response("html"))(""), {code: "INVALID_RESPONSE"});
});

test("会话随请求发送，写入带跨站请求校验头，过期后通知路由", async () => {
  let expired = 0;
  const request = createRequest("", async (url, options) => {
    assert.equal(options.credentials, "include");
    assert.equal(options.headers.get("X-Adoru-Request"), options.method === "POST" ? "1" : null);
    return Response.json({ error: { message: "请登录" } }, { status: 401 });
  }, () => expired++);
  await assert.rejects(request("/auth/login", { method: "POST" }));
  assert.equal(expired, 0);
  await assert.rejects(request("/users"));
  assert.equal(expired, 1);
});
