<script setup lang="ts">
import { useSystemStore } from "@/store/system";
import { PAGE_SIZE } from "@/config/runtime";
import SpriteStrip from "@/components/ui/SpriteStrip.vue";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import Sidebar from "@/components/layout/Sidebar.vue";
import TownMenu from "@/components/layout/TownMenu.vue";
import { postApi } from "@/api";
import { computed, onMounted, ref, watch } from "vue";
import type { PostResponse } from "@/types";

const system = useSystemStore();
const town = ref<InstanceType<typeof TownMenu>>();
const featured = ref(false);
const lists = ref<PostResponse[][]>();
const error = ref(false);
const posts = computed(() => lists.value?.[Number(featured.value)]);
const articles = ref<HTMLElement>();
function focusArticle(selector: string) {
    articles.value?.querySelector<HTMLAnchorElement>(selector)?.focus();
}
const activeIndex = ref(0);
const activePost = computed(() => posts.value?.[activeIndex.value]);
watch(featured, () => { activeIndex.value = 0; });
async function load() {
    error.value = false;
    try {
        lists.value = await Promise.all([
            postApi.list({ published: true, sort: "publishedAt", limit: PAGE_SIZE.home }),
            postApi.list({ published: true, sort: "publishedAt", featured: true, limit: PAGE_SIZE.home }),
        ]);
    } catch {
        error.value = true;
    }
}
onMounted(load);
</script>

<template>
    <Layout>
        <template #opening><TownMenu ref="town" /></template>
        <div class="wrap" @keydown.esc.exact="town?.returnToMenu()">
            <div v-if="system.site?.announcement || system.site?.siteDescription" class="speech mb-4 whitespace-pre-wrap break-words">
                <p v-if="system.site.siteDescription">{{ system.site.siteDescription }}</p>
                <p v-if="system.site.announcement"><b>公告　</b>{{ system.site.announcement }}</p>
            </div>
            <section id="journal" class="bag-screen" tabindex="-1" aria-label="冒险日志"
                @keydown.down.self.exact.prevent="focusArticle('a')"
                @keydown.up.self.exact.prevent="focusArticle('a:last-child')">
                <aside class="bag-pocket">
                    <h2>冒险日志</h2>
                    <div class="bag-art" :class="{ featured }"><SpriteStrip name="bag" /></div>
                    <div class="switches" @keydown="moveFocus($event, 'button')">
                        <button :aria-pressed="!featured" @click="featured = false">最新文章</button>
                        <button :aria-pressed="featured" @click="featured = true">精选文章</button>
                    </div>
                </aside>
                <div ref="articles" class="paper-list" :key="Number(featured)" aria-live="polite" @keydown="moveFocus($event, 'a')">
                    <p v-if="error" class="message">文章读取失败 <button class="pixel-btn" @click="load">重试</button></p>
                    <p v-else-if="!posts" class="message">正在读取日志…</p>
                    <p v-else-if="!posts.length" class="message">暂无{{ featured ? '精选' : '' }}文章</p>
                    <router-link v-for="(post, i) in posts" :key="post.id" :to="'/post/' + post.slug"
                        :class="{ cursor: i === activeIndex }" @mouseenter="activeIndex = i" @focus="activeIndex = i">
                        <span>{{ post.pinned ? "★ " : "" }}{{ post.title }}</span><time>{{ (post.publishedAt ?? post.createdAt)?.slice(0,10) }}</time>
                    </router-link>
                    <router-link to="/posts" @focus="activeIndex = -1" @mouseenter="activeIndex = -1" :class="{ cursor: activeIndex === -1 }">全部文章</router-link>
                </div>
                <div class="bag-description">
                    <i class="sprite" :key="activePost?.id ?? 'posts'" :class="featured ? 'star' : 'mail'"></i>
                    <div v-if="activePost">
                        <p>{{ activePost.title }}</p>
                        <span>{{ activePost.category?.name }}　{{ activePost.readingTime }} 分钟阅读　{{ activePost.views }} 次浏览</span>
                    </div>
                    <p v-else>按分类和标签筛选文章。</p>
                </div>
            </section>
            <Sidebar />
        </div>
    </Layout>
</template>
