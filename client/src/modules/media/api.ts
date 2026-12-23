import { compress } from "./utils/compress";
import type { MediaResponse, MediaCreate, MediaUpdate, MediaUploadResponse, MediaType, MediaTagResponse, MediaTagCreate, MediaTagUpdate } from "./types";
import { collection, dictionary, request } from "@/shared/api/resource";

type Filters = {
  media_type?: MediaType;
  tag_slug?: string;
  sort?: "title" | "uploadedAt" | "fileSize";
};

export const mediaApi = {
  ...collection<MediaResponse, MediaCreate, MediaUpdate, Filters>("/media"),
  async upload(file: File, cover = false) {
    const body = new FormData();
    body.append("file", await compress(file));
    return request<MediaUploadResponse>("/media/upload" + (cover ? "?cover=true" : ""), { method: "POST", body });
  },
};

export const mediaTagApi = dictionary<MediaTagResponse, MediaTagCreate, MediaTagUpdate>("/media-tags");
