import type {
  PostCategoryResponse,
  PostCategoryCreate,
  PostCategoryUpdate,
  PostTagResponse,
  PostTagCreate,
  PostTagUpdate,
  DexGenreResponse,
  DexGenreCreate,
  DexGenreUpdate,
  MediaTagResponse,
  MediaTagCreate,
  MediaTagUpdate
} from "@/types";
import { dictionary } from "./resource";

export const postCategoryApi = dictionary<PostCategoryResponse, PostCategoryCreate, PostCategoryUpdate>("/post-categories");

export const postTagApi = dictionary<PostTagResponse, PostTagCreate, PostTagUpdate>("/post-tags");

export const dexGenreApi = dictionary<DexGenreResponse, DexGenreCreate, DexGenreUpdate>("/dex-genres");

export const mediaTagApi = dictionary<MediaTagResponse, MediaTagCreate, MediaTagUpdate>("/media-tags");
