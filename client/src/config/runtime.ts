export const API_URL = ((import.meta.env.MODE!=="isolated" && import.meta.env.VITE_API_URL) || import.meta.env.BASE_URL + "api/v2").replace(/\/+$/, "");
export const GITHUB_USER = import.meta.env.VITE_GITHUB_USER || "adorukw";
export const PAGE_SIZE = { admin: 15, catalog: 12, search: 20, home: 6 } as const;
