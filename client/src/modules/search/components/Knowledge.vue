<script setup lang="ts">
import { ref, computed, watch, onMounted, shallowRef } from "vue";
import { useAuthStore } from "@/modules/auth/store";
import { useSystemStore } from "@/modules/shell/store/system";
import { request } from "@/shared/api/resource";
import { noteDocuments, notePaths, noteLink } from "@/modules/notes/api";
import { retrieve, type Document } from "../utils/retrieval";
import { confirmAction } from "@/shared/utils/feedback";
import type { SearchResultItem } from "@/shared/types/search";
const props = defineProps<{ keyword: string; notes: boolean; items: SearchResultItem[] }>();
const auth = useAuthStore(),
    system = useSystemStore();
const docs = shallowRef<Document[]>([]),
    cached = ref(0),
    warning = ref(""),
    limit = ref(5);
const matches = computed(() => (props.notes ? retrieve(props.keyword, docs.value) : []));
const sources = computed(() => {
    const site = props.items
        .filter((r) => r.type !== "media")
        .map((r) => ({
            title: r.title,
            url: "/" + r.type + "/" + encodeURIComponent(r.slug),
            text: (r.description || "").slice(0, 500),
        }));
    return [...matches.value.slice(0, 3), ...site, ...matches.value.slice(3)].filter((r) => r.text).slice(0, 6);
});
onMounted(async () => {
    if (!props.notes) return;
    const bodies = new Map<string, string>();
    try {
        const result = await noteDocuments();
        for (const note of result.cached) bodies.set(note.path, note.text);
        cached.value = bodies.size;
    } catch {
        warning.value = "本机存储不可用，只检索目录。";
    }
    docs.value = notePaths().map((path) => ({
        title: path,
        url: noteLink(path),
        body: bodies.get(path) ?? "",
    }));
});
const question = ref(props.keyword),
    answer = ref(""),
    busy = ref(false),
    error = ref("");
const excerpts = computed(() => sources.value.map((s) => s.title.slice(0, 500) + "\n" + s.text));
let version = 0;
watch([excerpts, question], () => {
    version++;
    answer.value = "";
    error.value = "";
});
async function ask() {
    const id = version;
    if (
        busy.value ||
        !question.value.trim() ||
        !(await confirmAction(
            "将问题和下方 " +
                sources.value.length +
                " 条标题及摘录发送至服务器配置的模型服务，可能涉及第三方和费用。确认发送？",
        )) ||
        version !== id
    )
        return;
    busy.value = true;
    try {
        const result = await request<{ text: string }>("/knowledge/ask", {
            method: "POST",
            body: JSON.stringify({ question: question.value.trim(), sources: excerpts.value }),
        });
        if (id === version) answer.value = result.text;
    } catch (e) {
        if (id === version) error.value = String(e);
    } finally {
        busy.value = false;
    }
}
</script>
<template>
    <section class="aw-stack mb-6">
        <details v-if="sources.length" class="panel aw-panel">
            <summary>知识库 · 查看 {{ sources.length }} 条资料摘录与来源</summary>
            <div class="aw-stack mt-4">
                <p>根据关键词从当前结果提取。点击编号查看原文。</p>
                <div class="speech" v-if="answer" style="white-space: pre-wrap">{{ answer }}</div>
                <p v-if="error" class="aw-alert" role="alert">{{ error }}</p>
                <div v-for="(s, i) in sources" :key="s.url">
                    <router-link class="key" :to="s.url">[{{ i + 1 }}] {{ s.title.slice(0, 500) }}</router-link>
                    <p>{{ s.text }}</p>
                </div>
                <template v-if="auth.isAdmin && system.info?.aiEnabled">
                    <label
                        >基于这些资料提问<textarea
                            v-model="question"
                            class="pixel-input w-full"
                            maxlength="500"
                            :disabled="busy"
                        />
                    </label>
                    <button class="pixel-btn" @click="ask" :disabled="busy || !question.trim()">
                        {{ busy ? "正在回答…" : "发送给模型" }}
                    </button>
                    <small>请核对引用，模型可能出错。媒体、私人文章和图鉴私密备注不参与检索。</small>
                </template>
                <small v-else>当前使用本地摘录，未调用模型。</small>
            </div>
        </details>
        <div class="panel aw-stack aw-panel" v-if="notes">
            <h2>笔记 · {{ matches.length }} 条</h2>
            <small
                >已检索目录和本机 {{ cached }} 篇正文。{{ warning }}
                <router-link class="key" to="/notes">同步更多笔记</router-link></small
            >
            <router-link v-for="hit in matches.slice(0, limit)" :key="hit.url" :to="hit.url">
                <b>{{ hit.title }}</b>
                <p>{{ hit.text || "仅目录命中，打开后可缓存正文" }}</p>
            </router-link>
            <button v-if="matches.length > limit" class="key" @click="limit += 10">更多笔记</button>
        </div>
    </section>
</template>
