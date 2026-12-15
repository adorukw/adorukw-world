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
    <aside id="trainer" class="profile" tabindex="-1" aria-label="训练家卡">
        <section class="trainer-card">
            <h2><span>TRAINER CARD</span><b>AdoruKW</b></h2>
            <div class="trainer-data">
                <dl>
                    <div><dt>文章</dt><dd>{{ posts.totalPostsCount }}</dd></div>
                    <div><dt>总字数</dt><dd>{{ posts.totalWordCount }}</dd></div>
                    <div><dt>浏览</dt><dd>{{ posts.totalViewsCount }}</dd></div>
                </dl>
                <i class="trainer-art"></i>
            </div>
            <div class="badges" aria-hidden="true"></div>
        </section>
        <div class="profile-index frame">
            <h2>文章分类</h2>
            <div class="tags">
                <router-link v-for="cat in sortedCategories" :key="cat.id" class="tag"
                    :to="{ path: '/archive', query: { category: cat.slug } }">
                    {{ cat.name }} ×{{ cat.count }}
                </router-link>
                <span v-if="!sortedCategories.length">暂无分类</span>
            </div>
            <h2>热门标签</h2>
            <div class="tags">
                <router-link class="tag" v-for="tag in sortedTags" :key="tag.id"
                    :to="{ path: '/archive', query: { tag: tag.slug } }">#{{ tag.name }}</router-link>
                <span v-if="!sortedTags.length">暂无标签</span>
            </div>
        </div>
    </aside>
</template>
