// 手动维护专用发布目录。只有本地与线上入口、当前构建资源均一致时才允许清理。
import { readFileSync, readdirSync, lstatSync, unlinkSync, realpathSync } from "node:fs";
import { resolve, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline/promises";

const dist = fileURLToPath(new URL("../dist/", import.meta.url));
const target = resolve(process.argv[2] || "/var/www/adoru-world");
const folder = join(target, "assets");
const files = readdirSync(join(dist, "assets"));
const sameBuild = () =>
    ["index.html", ...files.map((name) => join("assets", name))].every((name) =>
        readFileSync(join(dist, name)).equals(readFileSync(join(target, name))),
    );
if (realpathSync(folder) !== folder || !files.length || !sameBuild())
    throw new Error("目录或构建不一致，请核对发布位置和 client/dist。");
const current = new Set(files);
const old = readdirSync(folder, { withFileTypes: true })
    .filter(
        (entry) =>
            entry.isFile() &&
            !current.has(entry.name) &&
            /-[\w-]{8}\.(?:js|css|png|webp|mp3|woff2?|svg|jpe?g)$/i.test(entry.name),
    )
    .map((entry) => join(folder, entry.name));
console.log("疑似旧构建资源", old.length, "项");
for (const file of old) console.log(file);
if (old.length && process.argv.includes("--clean")) {
    const rl = createInterface({ input: process.stdin, output: process.stdout });
    try {
        if (
            (await rl.question("核对列表后输入 清理旧资源 继续，其他输入取消\n")) === "清理旧资源" &&
            sameBuild()
        ) {
            for (const file of old) if (lstatSync(file).isFile()) unlinkSync(file);
            console.log("已清理", old.length, "项");
        }
    } finally {
        rl.close();
    }
}
