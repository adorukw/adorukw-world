<script setup lang="ts">
import { onMounted, ref } from "vue";
import { backupApi, type Counts } from "@/modules/backup/api";
import { postApi } from "@/modules/posts/api";
import { dexApi } from "@/modules/dex/api";
const counts = ref<Counts>({}),
    error = ref("");
const cards = {
    posts: "文章",
    dexs: "图鉴",
    medias: "媒体",
    postRevisions: "文章版本",
    dexLogs: "图鉴日志",
    views: "累计阅读",
    words: "公开字数",
    avg: "图鉴均分",
};
async function load() {
    error.value = "";
    try {
        const [data, posts, dex] = await Promise.all([backupApi.counts(), postApi.stats(), dexApi.stats()]);
        counts.value = { ...data, views: posts.views, words: posts.words, avg: dex.averageRating ?? 0 };
    } catch (e) {
        error.value = e instanceof Error ? e.message : "读取失败";
    }
}
onMounted(load);
</script>
<template>
    <section class="panel aw-panel aw-stack">
        <h2>训练家记录</h2>
        <small>记录数含回收站。字数和阅读量仅统计公开文章。</small>
        <div class="aw-row">
            <router-link class="pixel-btn" to="/admin/write">写文章</router-link>
            <router-link class="key" to="/stats/dex">图鉴统计</router-link>
            <router-link class="key" to="/admin?tab=data">备份数据</router-link>
        </div>
        <p v-if="error" role="alert">{{ error }} <button class="key" @click="load">重试</button></p>
        <div class="aw-grid">
            <div class="aw-metric" v-for="(name, key) in cards" :key="key">
                {{ name }} <strong>{{ counts[key] ?? "—" }}</strong>
            </div>
        </div>
    </section>
</template>
