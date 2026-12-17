import type { PostResponse, PostCreate, PostUpdate, ArchiveItem } from "@/types";
import { request, collection } from "./resource";

type Filters = {
  published?: boolean;
  featured?: boolean;
  category?: string;
  tag?: string;
  sort?: "title" | "publishedAt" | "createdAt" | "views" | "readingTime";
};

export const postApi = {
  ...collection<PostResponse, PostCreate, PostUpdate, Filters>("/posts"),
  archives: () => request<ArchiveItem[]>("/posts/archives"),
  getRelated: (slug: string) => request<PostResponse[]>("/posts/slug/" + encodeURIComponent(slug) + "/related"),
  stats: () => request<{ posts: number; words: number; views: number }>("/posts/stats"),
};
