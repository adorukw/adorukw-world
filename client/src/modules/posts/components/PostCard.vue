<script setup lang="ts">
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { ref } from "vue";
import type { PostTagResponse, PostCategoryResponse } from "../types";

const failedCover = ref<string>();
defineProps<{
    slug: string;
    title: string;
    coverAlt?: string | null;
    coverImage?: string;
    tags: PostTagResponse[];
    category: PostCategoryResponse;
    date?: string;
    readingTime?: number;
    views?: number;
    pinned?: boolean;
    featured?: boolean;
    description?: string;
}>();
</script>

<template>
    <router-link class="pixel-card post-card" :to="{ name: 'Post', params: { slug } }"
        :style="{ '--category-color': category?.color || undefined }">
        <article class="entry">
            <img v-if="coverImage && failedCover !== coverImage" @error="failedCover = coverImage" class="thumb" :src="coverImage" :alt="coverAlt || ''" loading="lazy">
            <div v-else class="thumb"><i class="sprite mail"></i></div>
            <div class="entry-info">
                <div class="meta"><PixelBadge v-if="category" kind="category" :name="category.name" :color="category.color" />
                    <strong v-if="pinned">置顶</strong>
                    <time>{{ date?.slice(0,10) }}</time>
                    <i v-if="featured" class="sprite star" role="img" aria-label="精选"></i>
                </div>
                <h3>{{ title }}</h3>
                <p v-if="description">{{ description }}</p>
                <div class="meta">
                    <span v-if="readingTime">{{ readingTime }} 分钟</span>
                    <span v-if="views != null">{{ views }} 次浏览</span>
                    <PixelBadge v-for="tag in tags?.slice(0, 2)" :key="tag.id" :name="tag.name" :color="tag.color" />
                </div>
            </div>
        </article>
    </router-link>
</template>
