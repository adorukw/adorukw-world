<script setup lang="ts">
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { computed, onMounted, ref } from "vue";
import { request } from "@/shared/api/resource";
import { postApi } from "../api";
import type { PostTagResponse, PostCategoryResponse } from "../types";

const stats = ref({ posts: 0, words: 0, views: 0 });
const tags = ref<PostTagResponse[]>([]);
const categories = ref<PostCategoryResponse[]>([]);
onMounted(async () => {
    const [counts, labels, groups] = await Promise.allSettled([
        postApi.stats(), request<PostTagResponse[]>("/post-tags?public=true"), request<PostCategoryResponse[]>("/post-categories?public=true"),
    ]);
    if (counts.status === "fulfilled") stats.value = counts.value;
    if (labels.status === "fulfilled") tags.value = labels.value;
    if (groups.status === "fulfilled") categories.value = groups.value;
});
const popular = <T extends { count: number }>(items: T[]) =>
    [...items].sort((a, b) => b.count - a.count).slice(0, 10);
const sortedCategories = computed(() => categories.value.slice(0, 10));
const sortedTags = computed(() => popular(tags.value));
</script>

<template>
    <aside id="trainer" class="profile" tabindex="-1" aria-label="训练家卡">
        <section class="trainer-card">
            <h2><span>TRAINER CARD</span><b>AdoruKW</b></h2>
            <div class="trainer-data">
                <dl>
                    <div><dt>文章</dt><dd>{{ stats.posts }}</dd></div>
                    <div><dt>总字数</dt><dd>{{ stats.words }}</dd></div>
                    <div><dt>浏览</dt><dd>{{ stats.views }}</dd></div>
                </dl>
                <i class="trainer-art"></i>
            </div>
            <div class="badges" aria-hidden="true"></div>
        </section>
        <div class="profile-index frame">
            <h2>文章分类</h2>
            <div class="tags">
                <router-link v-for="cat in sortedCategories" :key="cat.id" class="badge-link"
                    :to="{ path: '/posts', query: { category: cat.slug } }">
                    <img v-if="cat.coverImage" :src="cat.coverImage" width="24" height="24" alt="">
                    <PixelBadge kind="category" :name="cat.name" :color="cat.color" :count="cat.count" />
                </router-link>
                <span v-if="!sortedCategories.length">暂无分类</span>
            </div>
            <h2>热门标签</h2>
            <div class="tags">
                <router-link class="badge-link" v-for="tag in sortedTags" :key="tag.id"
                    :to="{ path: '/posts', query: { tag: tag.slug } }">
                    <PixelBadge :name="tag.name" :color="tag.color" />
                </router-link>
                <span v-if="!sortedTags.length">暂无标签</span>
            </div>
        </div>
    </aside>
</template>
