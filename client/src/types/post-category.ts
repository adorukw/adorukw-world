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
