<script setup lang="ts">
import { ref } from "vue";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import PostsTable from "./PostsTable.vue";
import PostCategoriesTable from "./PostCategoriesTable.vue";
import PostTagsTable from "./PostTagsTable.vue";
import DexsTable from "./DexsTable.vue";
import DexGenresTable from "./DexGenresTable.vue";
import MediasTable from "./MediasTable.vue";
import MediaTagsTable from "./MediaTagsTable.vue";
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

const activeTab = ref<TabId>("posts");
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
                <div v-show="activeTab === 'posts'">
                    <PostsTable />
                </div>
                <div v-show="activeTab === 'postCategories'">
                    <PostCategoriesTable />
                </div>
                <div v-show="activeTab === 'postTags'">
                    <PostTagsTable />
                </div>
                <div v-show="activeTab === 'dexs'">
                    <DexsTable />
                </div>
                <div v-show="activeTab === 'dexGenres'">
                    <DexGenresTable />
                </div>
                <div v-show="activeTab === 'medias'">
                    <MediasTable />
                </div>
                <div v-show="activeTab === 'mediaTags'">
                    <MediaTagsTable />
                </div>
            </div>
        </section>
    </Layout>
</template>
