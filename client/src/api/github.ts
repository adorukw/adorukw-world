import { GITHUB_USER } from "@/config/runtime";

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

export async function getProfile() {
    const base = "https://api.github.com/users/" + encodeURIComponent(GITHUB_USER);
    const [user, repos] = await Promise.all([
        fetch(base), fetch(base + "/repos?sort=updated&per_page=10"),
    ]);
    if (!user.ok || !repos.ok) throw new Error(`GitHub API 响应异常 ${user.status} / ${repos.status}`);
    return { user: await user.json() as GitHubUser, repos: await repos.json() as GitHubRepo[] };
}
