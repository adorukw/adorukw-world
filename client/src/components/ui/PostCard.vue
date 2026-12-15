<script setup lang="ts">
import { ref } from "vue";
import type { PostTagResponse, PostCategoryResponse } from "@/types";

const failedCover = ref<string>();
defineProps<{
    title: string;
    coverImage?: string;
    tags: PostTagResponse[];
    category: PostCategoryResponse;
    date?: string;
    readingTime?: number;
    views?: number;
    featured?: boolean;
    description?: string;
}>();
</script>

<template>
    <article class="entry">
        <img v-if="coverImage && failedCover !== coverImage" @error="failedCover = coverImage" class="thumb" :src="coverImage" alt="" loading="lazy">
        <div v-else class="thumb"><i class="sprite mail"></i></div>
        <div class="entry-info">
            <div class="meta"><span v-if="category" class="tag">{{ category.name }}</span>
                <time>{{ date?.slice(0,10) }}</time>
                <i v-if="featured" class="sprite star" role="img" aria-label="精选"></i>
            </div>
            <h3>{{ title }}</h3>
            <p v-if="description">{{ description }}</p>
            <div class="meta">
                <span v-if="readingTime">{{ readingTime }} 分钟</span>
                <span v-if="views != null">{{ views }} 次浏览</span>
                <span v-for="tag in tags?.slice(0, 2)" :key="tag.id">#{{ tag.name }}</span>
            </div>
        </div>
    </article>
</template>
