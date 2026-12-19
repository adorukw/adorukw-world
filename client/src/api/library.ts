import { request } from "./resource";
import type { Background } from "@/store/settings";

export type Site = {
    siteName: string; siteDescription: string; siteLogo: string | null;
    siteStartedAt: string | null; announcement: string; githubUrl: string;
    defaultBackground: Background; defaultMusic: boolean;
    friends: { name: string; url: string }[];
};
export type Entry = { id: string; title: string; slug: string };
export type Revision = { id: string; title: string; content: string; createdAt: string };
export type DexLog = { id: string; logDate: string; progress: number | null; content: string };
export type Usage = { inline:number; posts: number; dex: number; categories: number };
export type Kind = "posts" | "dex" | "media";

function write<T>(path: string, data?: unknown) {
    return request<T>(path, { method: data ? "PUT" : "POST", body: JSON.stringify(data) });
}
const publicDex = (slug: string) => "/dex/slug/" + encodeURIComponent(slug);
export const library = {
    site: () => request<Site>("/system/site"),
    saveSite: (data: Site) => write<Site>("/system/site", data),
    restore: (kind: Kind, id: string) => write<void>("/trash/" + kind + "/" + id + "/restore"),
    history: (id: string) => request<Revision[]>("/posts/" + id + "/history"),
    revert: (id: string, revision: string) => write<void>("/posts/" + id + "/history/" + revision + "/restore"),
    selected: (id: string) => request<string[]>("/posts/" + id + "/dex"),
    link: (id: string, dexIds: string[]) => write<void>("/posts/" + id + "/dex", { dexIds }),
    entries: (slug: string) => request<Entry[]>("/posts/slug/" + encodeURIComponent(slug) + "/dex"),
    posts: (slug: string) => request<Entry[]>(publicDex(slug) + "/posts"),
    logs: (slug: string) => request<DexLog[]>(publicDex(slug) + "/logs"),
    addLog: (id: string, data: Omit<DexLog, "id">) =>
        request<DexLog>("/dex/" + id + "/logs", { method: "POST", body: JSON.stringify(data) }),
    deleteLog: (id: string, log: string) => request<void>("/dex/" + id + "/logs/" + log, { method: "DELETE" }),
    usage: (id: string) => request<Usage>("/media/" + id + "/usage"),
};
