import { GITHUB_USER } from "@/shared/config/runtime";
import type { NavItem, SocialLink } from "@/shared/types";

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
