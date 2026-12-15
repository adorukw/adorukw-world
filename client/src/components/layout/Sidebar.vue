<script setup lang="ts">
import { computed, onMounted } from "vue";
import { usePostStore, usePostTagStore, usePostCategoryStore } from "@/store";

const posts = usePostStore();
const tags = usePostTagStore();
const categories = usePostCategoryStore();
onMounted(() => {
    posts.getTotalPostsCount();
    posts.getTotalWords();
    posts.getTotalViews();
    tags.getPostTags();
    categories.getPostCategories();
});
const popular = <T extends { count: number }>(items: T[]) =>
    [...items].sort((a, b) => b.count - a.count).slice(0, 10);
const sortedCategories = computed(() => popular(categories.postCategories));
const sortedTags = computed(() => popular(tags.postTags));
</script>

<template>
    <aside class="side">
        <section class="panel">
            <h2 class="ribbon sun"><i class="sprite pack"></i>旅行者名片</h2>
            <div class="bio">
                <div class="portrait"><i class="sprite cat"></i></div>
                <div><h3>AdoruKW</h3><p>像素世界的记录者</p></div>
            </div>
            <dl class="stats">
                <div><dt>文章</dt><dd>{{ posts.totalPostsCount }}</dd></div>
                <div><dt>字数</dt><dd>{{ posts.totalWordCount }}</dd></div>
                <div><dt>浏览</dt><dd>{{ posts.totalViewsCount }}</dd></div>
            </dl>
        </section>
        <section v-if="sortedCategories.length" class="panel">
            <h2 class="ribbon"><i class="sprite folder"></i>热门分类</h2>
            <router-link v-for="cat in sortedCategories" :key="cat.id" class="option"
                :to="{ path: '/archive', query: { category: cat.slug } }">
                {{ cat.name }} <span>{{ cat.count }}</span>
            </router-link>
        </section>
        <section v-if="sortedTags.length" class="panel">
            <h2 class="ribbon"><i class="sprite leaf"></i>热门标签</h2>
            <div class="tags">
                <router-link class="tag" v-for="tag in sortedTags" :key="tag.id"
                    :to="{ path: '/archive', query: { tag: tag.slug } }">#{{ tag.name }} · {{ tag.count }}</router-link>
            </div>
        </section>
    </aside>
</template>
