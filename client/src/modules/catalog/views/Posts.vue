<script setup lang="ts">
import { PAGE_SIZE } from "@/shared/config/runtime";
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import Layout from "@/modules/shell/components/Layout.vue";
import CatalogFilters from "@/modules/catalog/components/CatalogFilters.vue";
import PostCard from "@/modules/posts/components/PostCard.vue";
import { useCatalog, useCatalogQuery } from "../useCatalog";
import { moveFocus } from "@/shared/utils/menuKeys";

const route = useRoute();
const { records, filtered, loading, error, load } = useCatalog();
const { field, reset, update } = useCatalogQuery();
const sort = field("sort");
const archiveLink = computed(() => {
    const { category, tag, q, featured } = route.query;
    return { name: "Archive", query: { category, tag, q, featured } };
});
const posts = computed(() => filtered.value.flatMap(item => "post" in item ? [item.post] : [])
    .sort((a, b) => {
        const newest = (b.publishedAt ?? b.createdAt).localeCompare(a.publishedAt ?? a.createdAt);
        switch (sort.value) {
            case "oldest": return -newest;
            case "views": return b.views - a.views || newest;
            case "short": return a.readingTime - b.readingTime || newest;
            case "title": return a.title.localeCompare(b.title, "zh-CN") || newest;
            default: return Number(b.pinned) - Number(a.pinned) || newest;
        }
    }));

const pageSize: number = PAGE_SIZE.catalog;
const pages = computed(() => Math.max(1, Math.ceil(posts.value.length / pageSize)));
const page = computed(() => Math.min(pages.value, Math.max(1, Math.floor(Number(route.query.page) || 1))));
const visible = computed(() => posts.value.slice((page.value - 1) * pageSize, page.value * pageSize));
const grid = ref<HTMLElement>();
async function turnPage(value: number) {
    await update({ page: value > 1 ? value : undefined });
    grid.value?.querySelector("a")?.focus({ preventScroll: true });
    grid.value?.scrollIntoView({ block: "start" });
}
</script>

<template>
    <Layout>
        <div class="wrap catalog">
            <header class="route-title">
                <h1><i class="sprite mail"></i>文章</h1>
                <p v-if="!loading && !error" aria-live="polite">{{ posts.length }} / {{ records.length }} 篇</p>
                <router-link :to="archiveLink" class="pixel-btn-small pixel-btn-blue">按月归档</router-link>
            </header>
            <CatalogFilters :records="records">
                <template #sort>
                    <select class="pixel-input" v-model="sort" aria-label="文章排序">
                        <option value="">最新发布</option>
                        <option value="oldest">最早发布</option>
                        <option value="views">浏览最多</option>
                        <option value="short">用时最短</option>
                        <option value="title">标题顺序</option>
                    </select>
                </template>
            </CatalogFilters>
            <p v-if="loading" role="status" class="speech"><i class="sprite ball loading-spinner"></i>正在读取文章…</p>
            <p v-else-if="error" role="alert" class="speech">文章读取失败 <button class="pixel-btn" @click="load">重试</button></p>
            <p v-else-if="!posts.length" class="speech" role="status">
                {{ records.length ? '没有符合条件的文章。' : '还没有发布文章。' }}
                <button v-if="records.length" class="pixel-btn" @click="reset">清除筛选</button>
            </p>
            <section v-else ref="grid" class="posts-grid" aria-label="文章列表" @keydown="moveFocus($event, 'a', true)">
                <PostCard v-for="post in visible" :key="post.id" :slug="post.slug"
                    :title="post.title" :cover-image="post.coverImage" :cover-alt="post.coverAlt" :description="post.description"
                    :category="post.category" :tags="post.tags" :date="post.publishedAt ?? post.createdAt" :pinned="post.pinned" :featured="post.featured"
                    :views="post.views" :reading-time="post.readingTime" />
            </section>
            <nav class="catalog-pager" v-if="pages > 1" aria-label="文章翻页">
                <button class="pixel-btn" :disabled="page === 1" @click="turnPage(page - 1)">上一页</button>
                <span aria-live="polite">{{ page }} / {{ pages }}</span>
                <button class="pixel-btn" :disabled="page === pages" @click="turnPage(page + 1)">下一页</button>
            </nav>
        </div>
    </Layout>
</template>
