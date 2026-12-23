import { GITHUB_USER } from "@/shared/config/runtime";

export interface GitHubRepo {
    id: number;
    name: string;
    full_name: string;
    description: string | null;
    html_url: string;
    homepage: string | null;
    language: string | null;
    stargazers_count: number;
    forks_count: number;
    topics: string[];
    updated_at: string;
    pushed_at: string;
    fork: boolean;
    archived: boolean;
}

export interface GitHubUser {
    login: string;
    avatar_url: string;
    html_url: string;
    public_repos: number;
    followers: number;
    following: number;
}

type Profile = { user: GitHubUser; repos: GitHubRepo[]; at: number };
export async function getProfile(force = false) {
    const key = "adoru:github:" + GITHUB_USER;
    let cached: Profile | undefined;
    try {
        const data = JSON.parse(localStorage.getItem(key) || "null");
        if (data?.user?.login && Array.isArray(data.repos) && Number.isFinite(data.at)) cached = data;
    } catch {
        /* 无本机缓存时直接访问 GitHub。 */
    }
    if (!force && cached && Date.now() - cached.at < 1800000) return { ...cached, notice: "本机缓存" };
    const signal = AbortSignal.timeout(10000);
    try {
        const base = "https://api.github.com/users/" + encodeURIComponent(GITHUB_USER);
        const [user, repos] = await Promise.all([
            fetch(base, { signal }),
            fetch(base + "/repos?sort=updated&per_page=10", { signal }),
        ]);
        if (!user.ok || !repos.ok) throw new Error(`GitHub API 响应异常 ${user.status} / ${repos.status}`);
        const data = {
            user: (await user.json()) as GitHubUser,
            repos: (await repos.json()) as GitHubRepo[],
            at: Date.now(),
        };
        try {
            localStorage.setItem(key, JSON.stringify(data));
        } catch {
            return { ...data, notice: "本机无法保存缓存" };
        }
        return { ...data, notice: "已同步" };
    } catch (e) {
        if (cached) return { ...cached, notice: "GitHub 更新失败，使用离线副本" };
        throw e;
    }
}
