import { test } from "node:test";
import assert from "node:assert/strict";
import { slugify, lineChanges, readDraft } from "../src/modules/posts/utils/writing.ts";
import { retrieve } from "../src/modules/search/utils/retrieval.ts";

test("标题转为可用的别名，保留中文", () => {
    assert.equal(slugify("  ＧＢＡ / 图鉴？ 2026 # "), "gba-图鉴-2026");
    assert.equal(slugify("??"), "");
});
test("历史对比保留 Markdown 字面量和行号", () => {
    assert.deepEqual(lineChanges("前言\nabc\n尾声", "前言\n\\n\n尾声"), {
        line: 2,
        removed: ["abc"],
        added: ["\\n"],
    });
    assert.equal(lineChanges("开始", "开始\n下一行").line, 2);
});
test("本机暂存只恢复有效期限内的数据，禁用浏览器存储也可工作", (t) => {
    const values = new Map();
    const old = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
    Object.defineProperty(globalThis, "localStorage", {
        configurable: true,
        value: { getItem: (key) => values.get(key), removeItem: (key) => values.delete(key) },
    });
    t.after(() => {
        if (old) Object.defineProperty(globalThis, "localStorage", old);
        else delete globalThis.localStorage;
    });
    const form = { title: "日记" };
    values.set("mine", JSON.stringify({ form, at: new Date().toISOString() }));
    values.set("old", JSON.stringify({ form, at: "2000-01-01" }));
    assert.deepEqual(readDraft("mine").form, form);
    assert.equal(readDraft("old"), null);
    assert.equal(values.has("old"), false);
    assert.equal(readDraft("other"), null);
    Object.defineProperty(globalThis, "localStorage", {
        configurable: true,
        get() {
            throw Error("disabled");
        },
    });
    assert.equal(readDraft("mine"), null);
});
test("本地检索要求多个词都命中，优先标题并在正文命中附近摘录", () => {
    const rows = [
        { title: "其他", url: "a", body: "文".repeat(1000) + "Vue, 进度" },
        { title: "Vue 进度", url: "b", body: "介绍" },
        { title: "Vue", url: "c", body: "" },
    ];
    const result = retrieve("vue，进度", rows);
    assert.deepEqual(
        result.map((i) => i.url),
        ["b", "a"],
    );
    assert.ok(result[1].text.includes("进度"));
    assert.deepEqual(retrieve("", rows), []);
});
