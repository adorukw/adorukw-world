<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import hljs from "highlight.js";
import "highlight.js/styles/atom-one-dark.css";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import FileTree from "@/components/ui/FileTree.vue";
import {
    noteDirectory,
    refreshNoteDirectory,
    repositoryUrl,
    fetchNoteContentRaw,
    type NoteTreeNode,
} from "@/api/notes";

const route = useRoute();
const router = useRouter();

const directory = ref(noteDirectory());
const treeNodes = computed(() => directory.value.tree);
onMounted(async () => {
    directory.value = await refreshNoteDirectory();
});

// Vue Router 已解码路径参数。直接打开笔记时无需等待目录更新。
const activeFilePath = computed(() => {
    const path = route.params.path;
    return (Array.isArray(path) ? path.join("/") : path) || null;
});
const noteContent = ref<string | null>(null);
const contentLoading = ref(false);
const contentError = ref<string | null>(null);
const retry = ref(0);

watch(
    [activeFilePath, retry],
    async ([filePath], _, onCleanup) => {
        noteContent.value = null;
        contentError.value = null;
        contentLoading.value = !!filePath;
        if (!filePath) return;

        const controller = new AbortController();
        const { signal } = controller;
        onCleanup(() => controller.abort());
        try {
            const content = await fetchNoteContentRaw(filePath, signal);
            if (!signal.aborted) noteContent.value = content;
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

const slugify = (text: string) => {
    return text
        .toLowerCase()
        .replace(/[^\w\u4e00-\u9fa5]+/g, "-")
        .replace(/^-+|-+$/g, "");
};

// 配置 marked 渲染器（与 PostDetail 保持一致的风格）
marked.use({
    breaks: true,
    gfm: true,
    renderer: {
        heading({ text, depth }) {
            const id = slugify(text);
            return `<h${depth} id="${id}" style="scroll-margin-top: 130px">${text}</h${depth}>`;
        },
        code({ text, lang }) {
            const language = lang || "";
            const validLang = !!(language && hljs.getLanguage(language));
            const highlighted = validLang
                ? hljs.highlight(text, { language }).value
                : hljs.highlightAuto(text).value;

            const encodedCode = encodeURIComponent(text);
            const langText = language ? language.toUpperCase() : "CODE";

            return `
        <div class="code-wrapper">
          <div class="code-header">
            <span class="code-lang">${langText}</span>
            <button class="copy-btn pixel-btn-small" data-code="${encodedCode}">
              复制
            </button>
          </div>
          <pre><code class="hljs ${language}">${highlighted}</code></pre>
        </div>
      `;
        },
    },
});

const renderedContent = computed(() => {
    if (!noteContent.value) return "";
    return marked.parse(noteContent.value) as string;
});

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

/** 复制按钮点击处理 */
async function handleContentClick(e: MouseEvent) {
    const target = e.target as HTMLElement;

    if (target.classList.contains("copy-btn")) {
        const encodedCode = target.getAttribute("data-code");
        if (encodedCode) {
            try {
                const code = decodeURIComponent(encodedCode);
                await navigator.clipboard.writeText(code);

                const originalText = target.innerText;
                target.innerText = "已复制!";
                target.classList.add("copied");

                setTimeout(() => {
                    target.innerText = originalText;
                    target.classList.remove("copied");
                }, 2000);
            } catch (err) {
                console.error("复制失败:", err);
                target.innerText = "失败";
            }
        }
    }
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
                <div
                    v-if="!activeFilePath && !contentLoading"
                    class="welcome-screen"
                >
                    <div class="welcome-card">
                        <i class="sprite book" style="--size: 64px"></i>
                        <h1 class="welcome-title">笔记</h1>
                        <p class="welcome-desc">
                            从目录选择一篇笔记开始阅读。
                        </p>
                        <div class="welcome-stats">
                            <div class="stat-item">
                                <span class="stat-number">{{
                                    totalFiles
                                }}</span>
                                <span class="stat-label">篇笔记</span>
                            </div>
                            <div class="stat-item">
                                <a class="stat-number" :href="repositoryUrl" target="_blank" rel="noopener">GitHub</a>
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
                <div
                    v-else-if="contentError"
                    class="content-status content-error"
                >
                    <span>{{ contentError }}</span>
                    <button
                        class="retry-btn"
                        @click="retry++"
                    >
                        重试
                    </button>
                </div>

                <!-- 正常显示笔记内容 -->
                <article v-else-if="noteContent !== null" class="note-article">
                    <!-- 面包屑导航 -->
                    <div class="note-breadcrumb">
                        <router-link to="/notes" class="breadcrumb-link"
                            >笔记</router-link
                        >
                        <span v-if="currentFolderPath" class="breadcrumb-sep"
                            >/</span
                        >
                        <span
                            v-if="currentFolderPath"
                            class="breadcrumb-folder"
                            >{{ currentFolderPath }}</span
                        >
                        <span class="breadcrumb-sep">/</span>
                        <span class="breadcrumb-current">{{
                            currentFileName
                        }}</span>
                    </div>

                    <!-- Markdown 渲染内容 -->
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
