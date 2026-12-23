import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";

// 只使用公开远端 main 的已提交路径，不读取工作区或笔记内容。
const repo = "adorukw/adorukw-notes";
const branch = "main";
const git = (...args) => execFileSync("git", args, { encoding: "utf8", maxBuffer: 32 * 1024 * 1024 });
const sha = git("-c", "credential.helper=", "ls-remote", "https://github.com/" + repo + ".git", "refs/heads/" + branch).split("\t")[0];
if (!/^[0-9a-f]{40}$/.test(sha)) throw new Error("无法确定公开分支版本");
const paths = git("-C", process.argv[2] || "../../adorukw-notes", "ls-tree", "-rz", "--name-only", sha)
    .split("\0").filter(path => /\.md$/i.test(path) && !/(^|\/)\./.test(path));
if (!paths.length) throw new Error("未找到公开 Markdown 文件");
writeFileSync(new URL("../src/modules/notes/notes-index.json", import.meta.url),
    JSON.stringify({ repo, branch, sha, paths }, null, 2) + "\n");
console.log("已生成笔记目录，共 " + paths.length + " 篇");
