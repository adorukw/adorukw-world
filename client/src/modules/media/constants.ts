import type { MediaTypeInfo } from "./types";

export const mediaTypes: MediaTypeInfo[] = [
  { id: "book", name: "书籍", slug: "book", icon: "📚", color: "#DDA0DD" },
  { id: "audio", name: "音频", slug: "audio", icon: "🎵", color: "#FFB347" },
  { id: "image", name: "图片", slug: "image", icon: "🖼️", color: "#E8F7FC" },
  { id: "video", name: "视频", slug: "video", icon: "🎥", color: "#4CAF50" },
];
