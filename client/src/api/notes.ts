import { cachedNote, cachedNotes, cacheNote } from "./noteCache";
import snapshot from "./notes-index.json";

export interface NoteTreeNode {
    name: string;
    path: string;
    type: "file" | "dir";
    children: NoteTreeNode[];
    filePath?: string;
}

interface IndexCache {
    updated?: number;
    paths: string[];
    refreshAt: number;
    notice?: string;
}

const { repo, branch } = snapshot;
const cacheKey = "notes:" + repo + ":" + branch + ":v1";
const treeUrl = `https://api.github.com/repos/${repo}/git/trees/${branch}?recursive=1`;
const rawUrl = `https://raw.githubusercontent.com/${repo}/${branch}`;
export const repositoryUrl = "https://github.com/" + repo;

function readCache(): IndexCache | undefined {
    try {
        const cached = JSON.parse(localStorage.getItem(cacheKey) || "null");
        if (
            Number.isFinite(cached?.refreshAt) &&
            Array.isArray(cached.paths) &&
            cached.paths.every((path: unknown) => typeof path === "string")
        )
            return cached;
    } catch {
        // 隐私模式下仍可使用内存和内置目录。
    }
}

let cache = readCache();
let pending: Promise<void> | undefined;

export function noteDirectory() {
    return {
        tree: buildTree(notePaths()),
        updated: cache?.updated,
        notice: cache?.notice,
    };
}

async function updateIndex() {
    let refreshAt = Date.now() + 60_000;
    try {
        const response = await fetch(treeUrl, { signal: AbortSignal.timeout(8000) });
        if (!response.ok) {
            const limited = response.status === 429 || response.headers.get("x-ratelimit-remaining") === "0";
            const reset = Number(response.headers.get("x-ratelimit-reset")) * 1000;
            const wait = Number(response.headers.get("retry-after")) * 1000;
            if (limited && reset > Date.now()) refreshAt = reset;
            if (wait > 0) refreshAt = Math.max(refreshAt, Date.now() + wait);
            throw new Error(limited || wait > 0 ? "GitHub 限流" : "GitHub 返回 " + response.status);
        }

        const data: { truncated: boolean; tree: { type: string; path: string }[] } = await response.json();
        if (data.truncated) throw new Error("GitHub 目录不完整");
        const paths = data.tree
            .filter((node) => node.type === "blob" && /\.md$/i.test(node.path) && !/(^|\/)\./.test(node.path))
            .map((node) => node.path);
        cache = { paths, updated: Date.now(), refreshAt: Date.now() + 30 * 60_000 };
    } catch (error) {
        const reason =
            error instanceof Error && error.message.startsWith("GitHub") ? error.message : "目录更新失败";
        const time = new Date(refreshAt).toLocaleTimeString("zh-CN");
        cache = {
            paths: notePaths(),
            updated: cache?.updated,
            refreshAt,
            notice: `${reason}，正在使用备用目录。${time} 后重新进入可更新。`,
        };
    }
    try {
        localStorage.setItem(cacheKey, JSON.stringify(cache));
    } catch {
        // 存储空间不足时沿用本次会话的缓存。
    }
}

export async function refreshNoteDirectory(force = false) {
    if (force || !cache || cache.refreshAt <= Date.now()) {
        pending ??= updateIndex().finally(() => {
            pending = undefined;
        });
        await pending;
    }
    return noteDirectory();
}

export const notePaths = () => cache?.paths ?? snapshot.paths;
export const noteLink = (path: string) =>
    "/notes/" + path.split("/").map(encodeURIComponent).join("/").replaceAll("(", "%28").replaceAll(")", "%29");
const prefix = cacheKey + ":";
export async function noteDocuments() {
    const index = new Set(notePaths());
    const cached = (await cachedNotes(prefix)).filter((note) => index.has(note.path));
    return { cached, paths: [...index] };
}

export async function fetchNoteContentRaw(filePath: string, signal: AbortSignal) {
    if (!/\.md$/i.test(filePath) || filePath.split("/").some((part) => !part || part === ".." || part === "."))
        throw new Error("无效的笔记路径");
    const encodedPath = filePath.split("/").map(encodeURIComponent).join("/");
    try {
        const response = await fetch(rawUrl + "/" + encodedPath, {
            signal: AbortSignal.any([signal, AbortSignal.timeout(9000)]),
        });
        if (!response.ok) throw new Error("读取笔记失败，HTTP " + response.status);
        const data = { path: filePath, text: await response.text(), at: Date.now() };
        signal.throwIfAborted();
        const stored = await cacheNote(prefix, data).then(
            () => true,
            () => false,
        );
        return { ...data, offline: false, stored };
    } catch (error) {
        signal.throwIfAborted();
        const saved = await cachedNote(prefix + filePath).catch(() => undefined);
        if (saved) return { ...saved, offline: true, stored: true };
        throw error;
    }
}

// 仅从 Markdown 路径构建目录，避免展示没有笔记的文件夹。
function buildTree(paths: string[]): NoteTreeNode[] {
    const root: NoteTreeNode[] = [];
    const folders = new Map<string, NoteTreeNode[]>();
    for (const filePath of paths) {
        const parts = filePath.split("/");
        const file = parts.pop()!;
        let level = root;
        let path = "";
        for (const name of parts) {
            path = path ? path + "/" + name : name;
            let children = folders.get(path);
            if (!children) {
                children = [];
                folders.set(path, children);
                level.push({ name, path, type: "dir", children });
            }
            level = children;
        }
        level.push({ name: file, path: filePath, type: "file", filePath, children: [] });
    }
    for (const level of [root, ...folders.values()]) {
        level.sort((a, b) =>
            a.type === b.type ? a.name.localeCompare(b.name, "zh-CN") : a.type === "dir" ? -1 : 1,
        );
    }
    return root;
}
