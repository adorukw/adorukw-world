import type {
  PostResponse,
  PostArchiveResponse,
  PostCreate,
  PostUpdate,
  ArchiveItem,
  PostCategoryResponse,
  PostCategoryCreate,
  PostCategoryUpdate,
  PostTagResponse,
  PostTagCreate,
  PostTagUpdate,
} from "./types";
import { request, collection, dictionary } from "@/shared/api/resource";

type Filters = {
  published?: boolean;
  featured?: boolean;
  category?: string;
  tag?: string;
  sort?: "title" | "publishedAt" | "createdAt" | "views" | "readingTime";
};

export const postApi = {
  ...collection<PostResponse, PostCreate, PostUpdate, Filters>("/posts"),
  summaries: (limit: number, featured = false) => request<PostArchiveResponse[]>(`/posts/summaries?limit=${limit}&featured=${featured}`),
  archives: () => request<ArchiveItem[]>("/posts/archives"),
  getRelated: (slug: string, signal?: AbortSignal) => request<PostResponse[]>("/posts/slug/" + encodeURIComponent(slug) + "/related", { signal }),
  stats: () => request<{ posts: number; words: number; views: number }>("/posts/stats"),
};

export const postCategoryApi = dictionary<PostCategoryResponse, PostCategoryCreate, PostCategoryUpdate>("/post-categories");

export const postTagApi = dictionary<PostTagResponse, PostTagCreate, PostTagUpdate>("/post-tags");
