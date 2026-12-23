import type { SearchResultItem } from "@/shared/types/search";
import { queryString, type Page } from "./http";
import { request } from "./resource";

export const searchApi = {
  search: (q: string, type: SearchResultItem["type"] | undefined, skip: number, limit: number, signal?: AbortSignal) =>
    request<Page<SearchResultItem>>("/search" + queryString({ q, type, skip, limit }), { signal }),
};
