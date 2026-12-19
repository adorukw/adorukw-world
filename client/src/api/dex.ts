import type { DexArchiveResponse, DexResponse, DexCreate, DexUpdate, DexStats, DexStatus, DexCategory } from "@/types";
import { request, collection } from "./resource";

type Filters = {
  favorite?: boolean;
  category?: DexCategory;
  status?: DexStatus;
  sort?: "title" | "createdAt" | "rating" | "year";
};

export const dexApi = {
  ...collection<DexResponse, DexCreate, DexUpdate, Filters>("/dex"),
  archives: () => request<DexArchiveResponse[]>("/dex/archives"),
  getRelated: (slug: string,signal?:AbortSignal) => request<DexResponse[]>("/dex/slug/" + encodeURIComponent(slug) + "/related",{signal}),
  stats: () => request<DexStats>("/dex/stats"),
};
