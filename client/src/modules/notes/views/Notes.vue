<script setup lang="ts">
import { searchApi } from "@/shared/api/search";
import type { SearchResultItem } from "@/shared/types/search";
import { formatDate, confirmAction } from "@/shared/utils/feedback";
import { onBeforeUnmount, ref, computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { renderMarkdown, handleContentClick } from "@/shared/utils/markdown";
import { moveFocus } from "@/shared/utils/menuKeys";
import Layout from "@/modules/shell/components/Layout.vue";
import FileTree from "../components/FileTree.vue";
import {
    noteDirectory,
    notePaths,
    noteLink,
    refreshNoteDirectory,
    repositoryUrl,
    fetchNoteContentRaw,
    type NoteTreeNode,
} from "../api";

const route = useRoute();
const router = useRouter();

const directory = ref(noteDirectory());
const info = ref(""),
    progress = ref(""),
    syncing = ref(false);
let sync: AbortController | undefined;
onBeforeUnmount(() => sync?.abort());
function timestamp(at?: number) {
    return at ? formatDate(new Date(at).toISOString()) : "内置目录";
}
async function synchronize() {
    if (syncing.value) {
        sync?.abort();
        return;
    }
    if (
        !(await confirmAction(
            "更新目录并从 GitHub 下载全部 Markdown 到本机，约 " + notePaths().length + " 篇。继续吗？",
        ))
    )
        return;
    syncing.value = true;
    sync = new AbortController();
    const { signal } = sync;
    try {
        progress.value = "更新目录中…";
        directory.value = await refreshNoteDirectory(true);
        const paths = notePaths();
        let index = 0,
            success = 0,
            failed = 0;
        async function worker() {
            while (!signal.aborted && index < paths.length) {
                const path = paths[index++];
                try {
                    const result = await fetchNoteContentRaw(path, signal);
                    if (result.stored && !result.offline) success++;
                    else failed++;
                } catch {
                    if (!signal.aborted) failed++;
                }
                progress.value = "已更新 " + success + " / " + paths.length + " · 未更新 " + failed;
            }
        }
        await Promise.all([worker(), worker(), worker()]);
        if (signal.aborted) progress.value = "已取消 · " + progress.value;
        else if (activeFilePath.value) retry.value++;
    } finally {
        syncing.value = false;
    }
}
const treeNodes = computed(() => directory.value.tree);
onMounted(async () => {
    directory.value = await refreshNoteDirectory();
});

// Vue Router 已解码路径参数。直接打开笔记时无需等待目录更新。
const activeFilePath = computed(() => {
    const path = route.params.path;
    return (Array.isArray(path) ? path.join("/") : path) || null;
});
const backlinks = ref<SearchResultItem[]>([]);
watch(
    activeFilePath,
    (path, _, cleanup) => {
        backlinks.value = [];
        if (!path) return;
        const key = noteLink(path);
        if (key.length > 200) return;
        const controller = new AbortController();
        cleanup(() => controller.abort());
        searchApi
            .search(key, "post", 0, 8, controller.signal)
            .then((result) => {
                if (!controller.signal.aborted) backlinks.value = result.items;
            })
            .catch(() => {
                /* 站内检索暂时不可用时仍可阅读笔记。 */
            });
    },
    { immediate: true },
);
const noteContent = ref<string | null>(null);
const contentLoading = ref(false);
const contentError = ref<string | null>(null);
const retry = ref(0);

watch(
    [activeFilePath, retry],
    async ([filePath], _, onCleanup) => {
        noteContent.value = null;
        info.value = "";
        contentError.value = null;
        contentLoading.value = !!filePath;
        if (!filePath) return;

        const controller = new AbortController();
        const { signal } = controller;
        onCleanup(() => controller.abort());
        try {
            const content = await fetchNoteContentRaw(filePath, signal);
            if (!signal.aborted) {
                noteContent.value = content.text;
                info.value =
                    (content.offline ? "离线副本" : content.stored ? "已缓存" : "本机存储不可用") +
                    " · " +
                    timestamp(content.at);
            }
        } catch (error) {
            if (!signal.aborted) {
                contentError.value = error instanceof Error ? error.message : "读取笔记失败";
            }
        } finally {
            if (!signal.aborted) contentLoading.value = false;
        }
    },
    { immediate: true },
);

function onFileSelect(filePath: string) {
    router.push({ name: "NoteDetail", params: { path: filePath.split("/") } });
}

// ──────────────────────────────────────────
// Markdown 渲染
// ──────────────────────────────────────────

const renderedContent = computed(() => renderMarkdown(noteContent.value ?? "").html);

/** 文件名（不含后缀），显示在面包屑里 */
const currentFileName = computed(() => {
    if (!activeFilePath.value) return "";
    const parts = activeFilePath.value.split("/");
    const last = parts[parts.length - 1];
    return last.replace(/\.md$/, "");
});

/** 当前文件所在目录路径（面包屑用） */
const currentFolderPath = computed(() => {
    if (!activeFilePath.value) return "";
    const parts = activeFilePath.value.split("/");
    parts.pop(); // 去掉文件名
    return parts.join(" / ");
});

/** 文件总数统计 */
const totalFiles = computed(() => countFiles(treeNodes.value));
function countFiles(nodes: NoteTreeNode[]): number {
    let count = 0;
    for (const node of nodes) {
        if (node.type === "file") count++;
        count += countFiles(node.children);
    }
    return count;
}
</script>

<template>
    <Layout>
        <div class="notes-page">
            <!-- ========== 左栏：目录树 ========== -->
            <aside class="notes-sidebar panel">
                <div class="sidebar-header">
                    <h2 class="ribbon"><i class="sprite book"></i> 笔记目录</h2>
                </div>

                <div class="px-3 py-2 text-sm aw-stack">
                    <span>目录 · {{ timestamp(directory.updated) }}</span>
                    <div class="aw-row">
                        <button
                            class="key"
                            :disabled="syncing"
                            @click="refreshNoteDirectory(true).then((d) => (directory = d))"
                        >
                            刷新目录
                        </button>
                        <button class="key" @click="synchronize">
                            {{ syncing ? "停止同步" : "同步全文" }}
                        </button>
                    </div>
                    <span role="status" v-if="progress">{{ progress }}</span>
                </div>
                <p v-if="directory.notice" role="status" class="text-sm px-3 py-2">
                    {{ directory.notice }}
                </p>
                <div class="sidebar-tree" @keydown="moveFocus($event, '.tree-node')">
                    <FileTree
                        :nodes="treeNodes"
                        :active-path="activeFilePath"
                        :level="0"
                        @select="onFileSelect"
                    />
                </div>
            </aside>

            <!-- ========== 右栏：笔记内容 ========== -->
            <div class="notes-content panel">
                <!-- 未选择任何笔记时显示欢迎页 -->
                <div v-if="!activeFilePath && !contentLoading" class="welcome-screen">
                    <div class="welcome-card">
                        <i class="sprite book" style="--size: 64px"></i>
                        <h1 class="welcome-title">笔记</h1>
                        <p class="welcome-desc">从目录选择一篇笔记开始阅读。</p>
                        <div class="welcome-stats">
                            <div class="stat-item">
                                <span class="stat-number">{{ totalFiles }}</span>
                                <span class="stat-label">篇笔记</span>
                            </div>
                            <div class="stat-item">
                                <a class="stat-number" :href="repositoryUrl" target="_blank" rel="noopener"
                                    >GitHub</a
                                >
                                <span class="stat-label">数据源</span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 内容加载中 -->
                <div v-else-if="contentLoading" class="content-status">
                    <div class="loading-spinner"></div>
                    <span>正在加载笔记...</span>
                </div>

                <!-- 内容加载失败 -->
                <div v-else-if="contentError" class="content-status content-error">
                    <span>{{ contentError }}</span>
                    <button class="retry-btn" @click="retry++">重试</button>
                </div>

                <!-- 正常显示笔记内容 -->
                <article v-else-if="noteContent !== null" class="note-article">
                    <!-- 面包屑导航 -->
                    <div class="note-breadcrumb">
                        <router-link to="/notes" class="breadcrumb-link">笔记</router-link>
                        <span v-if="currentFolderPath" class="breadcrumb-sep">/</span>
                        <span v-if="currentFolderPath" class="breadcrumb-folder">{{ currentFolderPath }}</span>
                        <span class="breadcrumb-sep">/</span>
                        <span class="breadcrumb-current">{{ currentFileName }}</span>
                    </div>

                    <div class="px-4 py-2 aw-row">
                        <small>{{ info }}</small
                        ><button class="key" @click="retry++">重新读取</button>
                        <router-link
                            class="key"
                            :to="{ path: '/search', query: { q: currentFileName, type: 'post' } }"
                            >查找相关文章</router-link
                        >
                    </div>
                    <div class="px-4 py-2 aw-row" v-if="backlinks.length">
                        引用此笔记的文章
                        <router-link
                            v-for="post in backlinks"
                            :key="post.id"
                            class="key"
                            :to="{ name: 'Post', params: { slug: post.slug } }"
                            >{{ post.title }}</router-link
                        >
                    </div>
                    <div class="note-body">
                        <div
                            class="prose prose-lg max-w-none note-content"
                            v-html="renderedContent"
                            @click="handleContentClick"
                        />
                    </div>
                </article>
            </div>
        </div>
    </Layout>
</template>
