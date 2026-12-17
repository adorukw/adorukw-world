<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import PostsTable from "./PostsTable.vue";
import DexsTable from "./DexsTable.vue";
import MediasTable from "./MediasTable.vue";
import { useAuthStore } from "@/store/auth";
import SiteEditor from "./SiteEditor.vue";
import DataManagement from "./DataManagement.vue";
import UsersTable from "./UsersTable.vue";
import TermTable from "./TermTable.vue";

type TabId =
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
    get: () => tabs.find(t => t.id === route.query.tab)?.id ?? "posts",
    set: (tab: TabId) => { router.replace({ query: { tab } }); },
});
const tabs: TabItem[] = [
    { id: "posts", label: "文章" },
    { id: "postCategories", label: "文章分类" },
    { id: "postTags", label: "文章标签" },
    { id: "dexs", label: "图鉴" },
    { id: "dexGenres", label: "图鉴题材" },
    { id: "medias", label: "媒体库" },
    { id: "mediaTags", label: "媒体标签" },
    { id: "users", label: "用户管理" },
    { id: "site", label: "站点设置" },
    { id: "data", label: "站点数据" },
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
        <header class="wrap route-title">
            <h1><i class="sprite" data-route="/admin"></i>管理</h1>
            <p class="grow">管理员 · {{ auth.user?.username }}</p>
            <button class="pixel-btn-small" @click="logout">退出登录</button>
        </header>

        <p v-if="error" class="wrap speech" role="alert">{{ error }}</p>
        <section class="py-4">
            <div class="max-w-6xl mx-auto px-4 relative z-10">
                <div
                    @keydown="moveFocus($event, 'button')" class="switches flex-wrap panel"
                >
                    <button
                        v-for="tab in tabs"
                        :key="tab.id"
                        @click="activeTab = tab.id"
                        :aria-pressed="activeTab === tab.id"
                    >
                        {{ tab.label }}
                    </button>
                </div>
            </div>
        </section>

        <section class="py-8">
            <div class="max-w-6xl mx-auto px-4">
                <PostsTable v-if="activeTab === 'posts'" />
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
