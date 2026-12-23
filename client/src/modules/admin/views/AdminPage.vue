<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { moveFocus } from "@/shared/utils/menuKeys";
import Layout from "@/modules/shell/components/Layout.vue";
import Overview from "@/modules/admin/components/Overview.vue";
import Storage from "@/modules/admin/components/Storage.vue";
import PostsTable from "@/modules/posts/components/PostsTable.vue";
import DexsTable from "@/modules/dex/components/DexsTable.vue";
import MediasTable from "@/modules/media/components/MediasTable.vue";
import { useAuthStore } from "@/modules/auth/store";
import SiteEditor from "@/modules/admin/components/SiteEditor.vue";
import DataManagement from "@/modules/backup/views/DataManagement.vue";
import UsersTable from "@/modules/auth/components/UsersTable.vue";
import TermTable from "@/modules/admin/components/TermTable.vue";

type TabId =
    | "overview"
    | "storage"
    | "trash"
    | "posts"
    | "postCategories"
    | "postTags"
    | "dexs"
    | "dexGenres"
    | "medias"
    | "mediaTags"
    | "site"
    | "data"
    | "users";
interface TabItem {
    id: TabId;
    label: string;
}

const route = useRoute();
const router = useRouter();
const activeTab = computed({
    get: () => tabs.find((t) => t.id === route.query.tab)?.id ?? "overview",
    set: (tab: TabId) => {
        router.replace({ query: { tab } });
    },
});
const bin = ref("posts");
const tabs: TabItem[] = [
    { id: "overview", label: "概览" },
    { id: "posts", label: "文章" },
    { id: "postCategories", label: "文章分类" },
    { id: "postTags", label: "文章标签" },
    { id: "dexs", label: "图鉴" },
    { id: "dexGenres", label: "图鉴题材" },
    { id: "medias", label: "媒体库" },
    { id: "mediaTags", label: "媒体标签" },
    { id: "storage", label: "文件检查" },
    { id: "trash", label: "回收站" },
    { id: "users", label: "用户管理" },
    { id: "site", label: "站点设置" },
    { id: "data", label: "站点数据" },
];
const groups = [
    { name: "内容", tabs: tabs.slice(0, 6) },
    { name: "资源", tabs: tabs.slice(6, 10) },
    { name: "系统", tabs: tabs.slice(10) },
];
const auth = useAuthStore();
const error = ref("");
let timer: number;

function login() {
    auth.clear();
    void router.replace({ name: "Login", query: { tab: activeTab.value } });
}

async function logout() {
    try {
        await auth.logout();
        login();
    } catch {
        error.value = "退出失败，请检查连接后重试。";
    }
}

async function verify() {
    if (document.hidden) return;
    await auth.refresh();
    if (!auth.isAdmin && route.name === "Admin") login();
}

onMounted(() => {
    window.addEventListener("adoru:session-expired", login);
    window.addEventListener("focus", verify);
    window.addEventListener("pageshow", verify);
    timer = window.setInterval(verify, 60000);
});

onUnmounted(() => {
    window.removeEventListener("adoru:session-expired", login);
    window.removeEventListener("focus", verify);
    window.removeEventListener("pageshow", verify);
    window.clearInterval(timer);
});
</script>

<template>
    <Layout v-if="auth.isAdmin">
        <p v-if="auth.error" role="alert" class="speech wrap">
            {{ auth.error }} <button class="pixel-btn-small" @click="verify">重试</button>
        </p>
        <header class="wrap route-title">
            <h1><i class="sprite" data-route="/admin"></i>管理</h1>
            <p class="grow">管理员 · {{ auth.user?.username }}</p>
            <button class="pixel-btn-small" @click="logout">退出登录</button>
        </header>

        <p v-if="error" class="wrap speech" role="alert">{{ error }}</p>
        <section class="py-4">
            <div class="max-w-6xl mx-auto px-4 relative z-10">
                <div
                    v-for="group in groups"
                    :key="group.name"
                    style="margin-bottom: 6px"
                    @keydown="moveFocus($event, 'button')"
                    class="switches flex-wrap panel"
                >
                    <b>{{ group.name }}</b>
                    <button
                        v-for="tab in group.tabs"
                        :key="tab.id"
                        @click="activeTab = tab.id"
                        :aria-pressed="activeTab === tab.id"
                    >
                        {{ tab.label }}
                    </button>
                </div>
            </div>
        </section>

        <section class="pb-8">
            <div class="max-w-6xl mx-auto px-4">
                <Overview v-if="activeTab === 'overview'" />
                <Storage v-else-if="activeTab === 'storage'" />
                <section v-else-if="activeTab === 'trash'">
                    <label
                        >回收站
                        <select v-model="bin">
                            <option value="posts">文章</option>
                            <option value="dex">图鉴</option>
                            <option value="media">媒体</option>
                        </select></label
                    >
                    <PostsTable v-if="bin === 'posts'" key="bin-post" />
                    <DexsTable v-if="bin === 'dex'" key="bin-dex" />
                    <MediasTable v-if="bin === 'media'" key="bin-media" />
                </section>
                <PostsTable v-else-if="activeTab === 'posts'" />
                <DexsTable v-else-if="activeTab === 'dexs'" />
                <MediasTable v-else-if="activeTab === 'medias'" />
                <SiteEditor v-else-if="activeTab === 'site'" />
                <DataManagement v-else-if="activeTab === 'data'" class="max-w-2xl mx-auto" />
                <UsersTable v-else-if="activeTab === 'users'" />
                <TermTable v-else :key="activeTab" :module="activeTab" />
            </div>
        </section>
    </Layout>
</template>
