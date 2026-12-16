<script setup lang="ts">
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import PostsTable from "./PostsTable.vue";
import DexsTable from "./DexsTable.vue";
import MediasTable from "./MediasTable.vue";
import TermTable from "./TermTable.vue";

type TabId =
    | "posts"
    | "postCategories"
    | "postTags"
    | "dexs"
    | "dexGenres"
    | "medias"
    | "mediaTags";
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
];
</script>

<template>
    <Layout>
        <header class="wrap route-title">
            <h1><i class="sprite" data-route="/admin"></i>管理</h1>
            <p>文章、图鉴与媒体库</p>
        </header>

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
                <TermTable v-else :key="activeTab" :module="activeTab" />
            </div>
        </section>
    </Layout>
</template>
