import type { MediaResponse, MediaCreate, MediaUpdate, MediaUploadResponse, MediaType } from "@/types";
import { collection, request } from "./resource";

type Filters = {
  media_type?: MediaType;
  tag_slug?: string;
  sort?: "title" | "uploadedAt" | "fileSize";
};

export const mediaApi = {
  ...collection<MediaResponse, MediaCreate, MediaUpdate, Filters>("/media"),
  upload(file: File) {
    const body = new FormData();
    body.append("file", file);
    return request<MediaUploadResponse>("/media/upload", { method: "POST", body });
  },
};
