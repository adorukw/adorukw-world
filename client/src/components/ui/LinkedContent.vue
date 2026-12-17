<script setup lang="ts">
import { ref, watch } from "vue";
import { library, type Entry, type DexLog } from "@/api/library";

const props = defineProps<{ kind: "posts" | "dex"; slug: string; source?: string | null }>();
const entries = ref<Entry[]>([]);
const logs = ref<DexLog[]>([]);
const failed = ref(false);
watch(() => props.slug, async (slug, _, cleanup) => {
    let current = true;
    cleanup(() => { current = false; });
    entries.value = [];
    logs.value = [];
    failed.value = false;
    try {
        const [links, journal] = props.kind === "dex"
            ? await Promise.all([library.posts(slug), library.logs(slug)])
            : [await library.entries(slug), []];
        if (current) {
            entries.value = links;
            logs.value = journal;
        }
    } catch {
        if (current) failed.value = true;
    }
}, { immediate: true });
</script>

<template>
    <div v-if="entries.length || logs.length || source || failed" class="panel links">
        <a v-if="source" :href="source" target="_blank" rel="noopener noreferrer">查看来源 ↗</a>
        <p v-if="failed">关联资料读取失败</p>
        <section v-if="entries.length">
            <h2 class="ribbon"><i class="sprite book"></i>{{ kind === "dex" ? "关联文章" : "关联图鉴" }}</h2>
            <router-link v-for="link in entries" :key="link.id"
                :to="{ name: kind === 'dex' ? 'Post' : 'DexDetail', params: { slug: link.slug } }">▶ {{ link.title }}</router-link>
        </section>
        <section v-if="logs.length">
            <h2 class="ribbon"><i class="sprite mail"></i>记录日志</h2>
            <div v-for="log in logs" :key="log.id">
                <time>{{ log.logDate }}</time><b v-if="log.progress != null"> · 进度 {{ log.progress }}</b>
                <p>{{ log.content }}</p>
            </div>
        </section>
    </div>
</template>

<style scoped>
.links { margin: 18px; padding: 14px; overflow-wrap: anywhere }
.links, section { display: grid; gap: 12px }
.links a:hover { text-decoration: underline }
.links p { white-space: pre-wrap }
</style>
