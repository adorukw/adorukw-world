<script setup lang="ts">
import Layout from "@/components/layout/Layout.vue";
import Sidebar from "@/components/layout/Sidebar.vue";
import PostCard from "@/components/ui/PostCard.vue";
import { postApi } from "@/api";
import { computed, onMounted, ref } from "vue";
import type { PostResponse } from "@/types";

const featured = ref(false);
const lists = ref<PostResponse[][]>();
const error = ref(false);
const posts = computed(() => lists.value?.[Number(featured.value)]);
async function load() {
    error.value = false;
    try {
        lists.value = await Promise.all([
            postApi.list({ published: true, limit: 6 }),
            postApi.list({ published: true, featured: true, limit: 6 }),
        ]);
    } catch {
        error.value = true;
    }
}
onMounted(load);
</script>

<template>
    <Layout>
        <div class="wrap">
            <section class="coast">
                <h1>Adoru<span>World</span></h1>
                <div class="dialog">
                    欢迎来到我的像素世界！<br>
                    在这里，记录技术、生活与游戏。<i class="caret"></i>
                </div>
            </section>
            <div class="home-grid">
                <section class="panel">
                    <div class="ribbon">
                        <h2><i class="sprite book"></i>冒险日志</h2>
                        <router-link to="/archive">全部归档 ›</router-link>
                    </div>
                    <div class="switches">
                        <button :aria-pressed="!featured" @click="featured = false">最新文章</button>
                        <button :aria-pressed="featured" @click="featured = true">精选文章</button>
                    </div>
                    <div class="entries" aria-live="polite">
                        <p v-if="error" class="message">文章读取失败 <button class="pixel-btn" @click="load">重试</button></p>
                        <p v-else-if="!posts" class="message">正在读取日志…</p>
                        <p v-else-if="!posts.length" class="message">暂无{{ featured ? '精选' : '' }}文章</p>
                        <router-link v-for="post in posts" :key="post.id" :to="'/post/' + post.slug">
                            <PostCard :title="post.title" :cover-image="post.coverImage" :tags="post.tags"
                                :category="post.category" :date="post.createdAt" :reading-time="post.readingTime"
                                :views="post.views" :description="post.description" :featured="post.featured" />
                        </router-link>
                    </div>
                </section>
                <Sidebar />
            </div>
        </div>
    </Layout>
</template>
