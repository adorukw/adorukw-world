<script setup lang="ts">
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { useRoute } from "vue-router";
import { renderMarkdown, handleContentClick } from "@/shared/utils/markdown";
import Layout from "@/modules/shell/components/Layout.vue";
import PostCard from "../components/PostCard.vue";
import PixelButton from "@/shared/components/ui/PixelButton.vue";
import TocTree from "../components/TocTree.vue";
import LinkedContent from "@/modules/library/components/LinkedContent.vue";
import { formatDate } from "@/shared/utils/feedback";
import { postApi } from "../api";
import { useDetail } from "@/shared/composables/useDetail";

const route = useRoute();
const readingProgress = ref(0);
const { record: post, related: relatedPosts, loading, error, missing, reload } = useDetail(postApi);
const documentView = computed(() => renderMarkdown(post.value?.content ?? ""));
const tocItems = computed(() => documentView.value.toc);
const renderedContent = computed(() => documentView.value.html);

const handleScroll = () => {
    const scrollTop = window.scrollY;
    const docHeight =
        document.documentElement.scrollHeight - window.innerHeight;
    readingProgress.value = Math.min(
        100,
        Math.round((scrollTop / Math.max(1, docHeight)) * 100),
    );
};

const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
};

onMounted(() => {
    window.addEventListener("scroll", handleScroll);
});

onUnmounted(() => window.removeEventListener("scroll", handleScroll));

watch(
    () => route.params.slug,
    () => {
        window.scrollTo(0, 0);
        readingProgress.value = 0;
    },
);
</script>

<template>
    <Layout>
        <template v-if="post">
            <progress class="progress" max="100" :value="readingProgress" aria-label="阅读进度"></progress>
            <article>
                <header class="wrap reading-head">
                    <h1>{{ post.title }}</h1>
                    <div class="meta">
                        <time>{{ formatDate(post.publishedAt ?? post.createdAt) }}</time>
                        <span>{{ post.wordCount }} 字</span>
                        <span>{{ post.readingTime }} 分钟阅读</span>
                        <span>{{ post.views }} 次阅读</span>
                    </div>
                </header>
                <div class="wrap">
                    <div
                        class="pb-4"
                    >
                        <!-- 改成 flex 布局 -->
                        <div class="flex gap-8">
                            <!-- 左列：正文 -->
                            <div class="flex-1 min-w-0">
                                <div
                                    class="pixel-card p-4 md:p-10"
                                >
                                    <div v-if="post.coverImage" class="mb-8">
                                        <img
                                            :src="post.coverImage"
                                            :alt="post.coverAlt || post.title"
                                            class="w-full h-64 md:h-96 object-cover border-4 border-black rounded-lg"
                                        />
                                    </div>

                                    <div
                                        class="flex flex-wrap gap-2 mb-8 border-b-2 border-gray-100 pb-6"
                                    >
                                        <PixelBadge v-for="tag in post.tags" :key="tag.id"
                                            :name="tag.name" :color="tag.color" />
                                    </div>

                                    <div
                                        class="prose prose-lg max-w-none article-content"
                                        v-html="renderedContent"
                                        @click="handleContentClick"
                                    />
                                </div>
                            </div>

                            <!-- 右列：侧边栏目录 -->
                            <aside class="hidden lg:block w-72 shrink-0">
                                <div
                                    class="sticky top-32 pixel-box"
                                >
                                    <h3
                                        class="pixel-text text-lg font-bold mb-4 flex items-center gap-2 border-b-2 border-black pb-2"
                                    >
                                        目录
                                    </h3>
                                    <nav
                                        class="text-sm max-h-[70vh] overflow-y-auto"
                                    >
                                        <TocTree :items="tocItems" />
                                    </nav>
                                </div>
                            </aside>
                        </div>

                        <LinkedContent kind="posts" :slug="post.slug" :source="post.sourceUrl" />
                        <div
                            class="mt-12 pt-8 border-t-4 border-black border-dashed"
                        >
                            <div
                                class="speech mb-8"
                            >
                                <p class="mb-0">
                                    感谢阅读！如果这篇文章对你有帮助，欢迎分享给更多人。
                                </p>
                            </div>

                            <div class="flex flex-wrap gap-4 justify-center">
                                <PixelButton @click="scrollToTop">
                                    返回顶部
                                </PixelButton>
                                <router-link class="pixel-btn" to="/">返回首页</router-link>
                            </div>
                        </div>
                    </div>
                </div>

                <section
                    v-if="relatedPosts.length"
                    class="py-12 overflow-hidden relative border-t-4 border-black"
                >
                    <div class="absolute inset-0 gold-pattern opacity-10"></div>
                    <div class="max-w-6xl mx-auto px-4 relative z-10">
                        <h2
                            class="map-caption pixel-text text-2xl mb-8 flex items-center justify-center gap-3"
                        >
                            <i class="sprite book"></i> 相关文章
                        </h2>
                        <div class="grid gap-6">
                            <PostCard
                                v-for="relatedPost in relatedPosts"
                                :key="relatedPost.id"
                                :slug="relatedPost.slug"
                                class="transform transition-transform hover:-translate-y-2"
                                :title="relatedPost.title"
                                :cover-image="relatedPost.coverImage" :cover-alt="relatedPost.coverAlt"
                                :tags="relatedPost.tags"
                                :category="relatedPost.category"
                                :date="relatedPost.publishedAt ?? relatedPost.createdAt"
                                :reading-time="relatedPost.readingTime"
                            />
                        </div>
                    </div>
                </section>
            </article>
        </template>

        <template v-else-if="loading">
            <div
                class="min-h-[60vh] flex items-center justify-center bg-gray-50"
            >
                <div
                    class="text-center pixel-box"
                >
                    <i class="sprite search mb-4" style="--size: 48px"></i>
                    <h2 class="pixel-text text-2xl mb-4 font-bold">
                        文章正在加载中...
                    </h2>
                    <p class="mb-8 text-gray-600 font-medium">请耐心等待...</p>
                </div>
            </div>
        </template>

        <template v-else>
            <div
                class="min-h-[60vh] flex items-center justify-center bg-gray-50"
            >
                <div
                    class="text-center pixel-box"
                >
                    <i class="sprite search mb-4" style="--size: 48px"></i>
                    <h2 class="pixel-text text-2xl mb-4 font-bold">
                        {{ missing ? "文章未找到" : "暂时无法加载文章" }}
                    </h2>
                    <p class="mb-8 text-gray-600 font-medium">
                        {{ missing ? "文章不存在或已移除。" : error }}
                    </p>
                    <button v-if="!missing" class="pixel-btn" @click="reload">重试</button>
                    <router-link
                        to="/"
                        class="pixel-btn pixel-btn-blue"
                    >
                        返回首页
                    </router-link>
                </div>
            </div>
        </template>
    </Layout>
</template>
