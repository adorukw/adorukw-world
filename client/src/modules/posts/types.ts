export interface PostCategoryResponse {
  id: string;
  name: string;
  slug: string;
  description?: string;
  count: number;
  sortOrder?: number;
  visible?: boolean;
  coverImage?: string;
  icon?: string;
  color?: string;
}

export interface PostCategoryCreate {
  name: string;
  slug: string;
  description?: string;
  sortOrder?: number;
  visible?: boolean;
  coverImage?: string;
  icon?: string;
  color?: string;
}

export interface PostCategoryUpdate {
  name?: string;
  slug?: string;
  description?: string;
  sortOrder?: number;
  visible?: boolean;
  coverImage?: string;
  icon?: string;
  color?: string;
}

export interface PostTagResponse {
  id: string;
  name: string;
  slug: string;
  color?: string;
  count: number;
}

export interface PostTagCreate {
  name: string;
  slug: string;
  color?: string;
}

export interface PostTagUpdate {
  name?: string;
  slug?: string;
  color?: string;
}

export interface PostResponse {
  id: string;
  slug: string;
  title: string;
  description?: string;
  content: string;
  coverImage?: string;
  createdAt: string;
  updatedAt: string;
  coverAlt?: string | null;
  publishedAt: string | null;
  visibility: "private" | "public";
  pinned: boolean;
  sourceUrl?: string;
  published: boolean;
  featured: boolean;
  category: PostCategoryResponse;
  tags: PostTagResponse[];
  readingTime: number;
  wordCount: number;
  views: number;
}

export type PostArchiveResponse = Omit<PostResponse, "content">;

export interface ArchiveItem {
  year: number;
  month: number;
  posts: PostArchiveResponse[];
}

export interface PostCreate {
  title: string;
  slug: string;
  description?: string | null;
  content: string;
  coverImage?: string | null;
  visibility?: "private" | "public";
  pinned?: boolean;
  sourceUrl?: string | null;
  published?: boolean;
  featured?: boolean;
  categoryId: string;
  tagIds: string[];
}

export type PostUpdate = Partial<PostCreate>;
