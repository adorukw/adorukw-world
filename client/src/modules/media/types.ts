export type MediaTagResponse = {
  id: string;
  name: string;
  slug: string;
  color?: string;
};

export type MediaTagCreate = {
  name?: string;
  slug?: string;
  color?: string;
};

export type MediaTagUpdate = {
  name?: string;
  slug?: string;
  color?: string;
};

export type MediaType = "image" | "audio" | "book" | "video";

export interface MediaTypeInfo {
  id: string;
  name: string;
  slug: string;
  icon: string;
  color: string;
}

export interface MediaCreate {
  slug: string;
  title: string;
  originalName?: string;
  filePath: string;
  fileSize: number;
  mimeType: string;
  mediaType: MediaType;
  description?: string;
  altText?: string;
  metaData?: Record<string, any>;
  tagIds?: string[];
}

export interface MediaUpdate {
  slug?: string;
  title?: string;
  description?: string;
  altText?: string;
  metaData?: Record<string, any>;
  tagIds?: string[];
}

export interface MediaResponse {
  id: string;
  slug: string;
  title: string;
  originalName?: string;
  filePath: string;
  fileSize: number;
  mediaType: MediaType;
  mimeType: string;
  extension: string;
  description?: string;
  altText?: string;
  metaData: Record<string, any>;
  fileHash?: string;
  uploadedAt: string;
  tags: MediaTagResponse[];
}

export interface MediaUploadResponse {
  reused: boolean;
  fileHash: string;
  metadata: Record<string, unknown>;
  originalName?: string;
  filePath: string;
  fileSize: number;
  mimeType: string;
  extension: string;
  mediaType: MediaType;
}
