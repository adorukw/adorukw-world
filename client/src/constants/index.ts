import { GITHUB_USER } from "@/config/runtime";
import type {
  NavItem,
  SocialLink,
  DexCategoryInfo,
  DexStatusInfo,
  MediaTypeInfo,
} from "@/types";

export const navItems: NavItem[] = [
  { name: "首页", path: "/", icon: "🏠" },
  { name: "文章", path: "/posts", icon: "✉️" },
  { name: "笔记", path: "/notes", icon: "📓" },
  { name: "图鉴", path: "/dex", icon: "📖" },
  { name: "归档", path: "/archive", icon: "📚" },
  { name: "项目", path: "/project", icon: "🏗️" },
  { name: "管理", path: "/admin", icon: "🛠️" },
  { name: "设置", path: "/settings", icon: "⚙️" },
];

export const socialLinks: SocialLink[] = [
  {
    name: "GitHub",
    url: "https://github.com/" + GITHUB_USER,
  },
  {
    name: "B站",
    url: "https://space.bilibili.com/59931999",
  },
];

export const dexCategories: DexCategoryInfo[] = [
  {
    id: "anime",
    name: "动画",
    slug: "anime",
    icon: "📺",
    color: "#FF6B6B",
    bgColor: "#FFE8E8",
  },
  {
    id: "movie",
    name: "电影",
    slug: "movie",
    icon: "🎬",
    color: "#4ECDC4",
    bgColor: "#E8FFFE",
  },
  {
    id: "tv",
    name: "电视剧",
    slug: "tv",
    icon: "📡",
    color: "#45B7D1",
    bgColor: "#E8F7FC",
  },
  {
    id: "game",
    name: "游戏",
    slug: "game",
    icon: "🎮",
    color: "#96CEB4",
    bgColor: "#F0FFF4",
  },
  {
    id: "book",
    name: "书籍",
    slug: "book",
    icon: "📚",
    color: "#DDA0DD",
    bgColor: "#FFF0FF",
  },
  {
    id: "music",
    name: "音乐",
    slug: "music",
    icon: "🎵",
    color: "#FFB347",
    bgColor: "#FFF8E8",
  },
  {
    id: "other",
    name: "其他",
    slug: "other",
    icon: "❓",
    color: "#607D8B",
    bgColor: "#E8F7FC",
  },
];

export const dexStatuses: DexStatusInfo[] = [
  { id: "planned", name: "计划中", slug: "planned", icon: "📋", color: "#607D8B" },
  { id: "in_progress", name: "进行中", slug: "in_progress", icon: "▶", color: "#2196F3" },
  { id: "paused", name: "暂停", slug: "paused", icon: "⏸", color: "#FF9800" },
  { id: "completed", name: "已完成", slug: "completed", icon: "✅", color: "#4CAF50" },
  { id: "dropped", name: "已放弃", slug: "dropped", icon: "❌", color: "#9E9E9E" },
];

const verbs: Record<string, string> = { anime: "看", movie: "看", tv: "看", game: "玩", book: "读", music: "听" };
export function dexStatusName(status: string, category: string) {
  const verb = verbs[category];
  if (verb && status === "planned") return "想" + verb;
  if (verb && status === "in_progress") return "在" + verb;
  if (verb && status === "completed") return "已" + verb;
  return dexStatuses.find(s => s.id === status)?.name ?? status;
}

export const mediaTypes: MediaTypeInfo[] = [
  { id: "book", name: "书籍", slug: "book", icon: "📚", color: "#DDA0DD" },
  { id: "audio", name: "音频", slug: "audio", icon: "🎵", color: "#FFB347" },
  { id: "image", name: "图片", slug: "image", icon: "🖼️", color: "#E8F7FC" },
  { id: "video", name: "视频", slug: "video", icon: "🎥", color: "#4CAF50" },
];
