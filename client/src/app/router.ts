import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/modules/auth/store";
import type { RouteRecordRaw } from "vue-router";

const routes: RouteRecordRaw[] = [
  { path:"/stats/dex",name:"DexStats",component:()=>import("@/modules/dex/views/DexStats.vue"),meta:{title:"图鉴统计"} },
  { path: "/:pathMatch(.*)*", name: "NotFound", component: () => import("@/modules/shell/views/NotFound.vue"), meta:{title:"页面不存在"} },
  { path: "/admin/write/:id?", name:"Write", component:()=>import("@/modules/posts/views/Writer.vue"), meta:{requiresAdmin:true,title:"文章编辑器"} },
  {
    path: "/",
    name: "Home",
    component: () => import("@/modules/site/views/Home.vue"),
    meta: { title: "首页" },
  },
  {
    path: "/posts",
    name: "Posts",
    component: () => import("@/modules/catalog/views/Posts.vue"),
    meta: { title: "文章" },
  },
  {
    path: "/post/:slug",
    name: "Post",
    component: () => import("@/modules/posts/views/PostDetail.vue"),
    meta: { title: "文章详情" },
  },
  {
    path: "/post-search",
    redirect: to => ({ name: "Search", query: to.query }),
  },
  {
    path: "/dex",
    name: "Dex",
    component: () => import("@/modules/catalog/views/Dex.vue"),
    meta: { title: "图鉴" },
  },
  {
    path: "/dex/:slug",
    name: "DexDetail",
    component: () => import("@/modules/dex/views/DexDetail.vue"),
    meta: { title: "图鉴详情" },
  },
  {
    path: "/archive",
    name: "Archive",
    component: () => import("@/modules/catalog/views/Archive.vue"),
    meta: { title: "归档" },
  },
  {
    path: "/project",
    name: "Project",
    component: () => import("@/modules/site/views/Project.vue"),
    meta: { title: "项目" },
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("@/modules/auth/views/Login.vue"),
    meta: { title: "账户登录" },
  },
  {
    path: "/admin",
    name: "Admin",
    component: () => import("@/modules/admin/views/AdminPage.vue"),
    meta: { title: "后台管理", requiresAdmin: true },
  },
  {
    path: "/settings",
    name: "Settings",
    component: () => import("@/modules/shell/views/Settings.vue"),
    meta: { title: "设置" },
  },
  {
    path: "/search",
    name: "Search",
    component: () => import("@/modules/search/views/GlobalSearch.vue"),
    meta: { title: "搜索" },
  },
  {
    path: "/notes",
    name: "Notes",
    component: () => import("@/modules/notes/views/Notes.vue"),
    meta: { title: "笔记" },
  },
  {
    path: "/notes/:path*",
    name: "NoteDetail",
    component: () => import("@/modules/notes/views/Notes.vue"),
    meta: { title: "笔记" },
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition;
    if (to.path === from.path && (to.name === "Posts" || to.name === "Archive" || to.name === "Dex")) return false;
    return { top: 0 };
  },
});

router.beforeEach(async (to) => {
  if (to.meta.requiresAdmin || to.name === "Login" || to.name === "Search") {
    const auth = useAuthStore();
    await auth.refresh();
    if (to.meta.requiresAdmin && !auth.isAdmin) {
      return { name: "Login", query: { tab: to.name==="Write"?"posts":to.query.tab }, replace: true };
    }
    if (to.name === "Login" && auth.isAdmin) {
      return { name: "Admin", query: { tab: to.query.tab }, replace: true };
    }
  }
});

export default router;
