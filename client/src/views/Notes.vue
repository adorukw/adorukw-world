<script setup lang="ts">
/**
 * 笔记页面
 *
 * 从 GitHub 仓库 adorukw/Note 读取所有 .md 文件，
 * 左栏显示目录树，右栏渲染 Markdown 内容。
 *
 * 核心逻辑：
 *   1. onMounted → fetchNoteTree() 拿到完整文件树（1 次 API 调用）
 *   2. 点击文件 → fetchNoteContentRaw() 读取 raw 内容
 *   3. marked.parse() → 渲染为 HTML
 *
 * 数据流：
 *   GitHub Tree API → 树形结构 → FileTree 组件
 *          ↓ 点击文件
 *   raw.githubusercontent.com → Markdown 文本 → marked → HTML
 */

import { ref, computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import hljs from "highlight.js";
import "highlight.js/styles/atom-one-dark.css";
import Layout from "@/components/layout/Layout.vue";
import FileTree from "@/components/ui/FileTree.vue";
import { fetchNoteTree, fetchNoteContentRaw } from "@/api/notes";
import type { NoteTreeNode } from "@/api/notes";

// ──────────────────────────────────────────
// 状态
// ──────────────────────────────────────────

const route = useRoute();
const router = useRouter();

/** 文件树（从 GitHub API 获取） */
const treeNodes = ref<NoteTreeNode[]>([]);
/** 文件树加载状态 */
const treeLoading = ref(true);
/** 文件树加载错误 */
const treeError = ref<string | null>(null);

/** 当前选中的文件路径 */
const activeFilePath = ref<string | null>(null);
/** 当前笔记的原始 Markdown */
const noteContent = ref<string | null>(null);
/** 笔记内容加载状态 */
const contentLoading = ref(false);
/** 笔记内容加载错误 */
const contentError = ref<string | null>(null);

// ──────────────────────────────────────────
// 生命周期
// ──────────────────────────────────────────

onMounted(async () => {
    await loadTree();

    // 如果 URL 中有路径参数（如 /notes/技术笔记/Python/系统教程.md）
    // 则自动加载对应文件
    const raw = route.params.path;
    const pathParam = Array.isArray(raw) ? raw.join("/") : raw;
    if (pathParam) {
        loadNote(decodeURIComponent(pathParam));
    }
});

// 监听路由变化（点击笔记内链接或浏览器前进/后退）
watch(
    () => route.params.path,
    (newPath) => {
        if (newPath) {
            const pathParam = Array.isArray(newPath)
                ? newPath.join("/")
                : newPath;
            loadNote(decodeURIComponent(pathParam));
        } else {
            // 回到了 /notes，清空内容
            noteContent.value = null;
            activeFilePath.value = null;
        }
    },
);

// ──────────────────────────────────────────
// 函数
// ──────────────────────────────────────────

/**
 * 加载文件树
 */
async function loadTree() {
    treeLoading.value = true;
    treeError.value = null;
    try {
        treeNodes.value = await fetchNoteTree();
    } catch (err: any) {
        console.error("加载文件树失败:", err);
        treeError.value = err.message || "加载笔记目录失败，请稍后重试";
    } finally {
        treeLoading.value = false;
    }
}

/**
 * 选中某个笔记文件 → 加载内容并更新 URL
 */
async function loadNote(filePath: string) {
    if (activeFilePath.value === filePath && noteContent.value) {
        return; // 已经是这个文件，无需重复加载
    }

    activeFilePath.value = filePath;
    noteContent.value = null;
    contentLoading.value = true;
    contentError.value = null;

    // 更新 URL（实现可分享链接和浏览器前进后退）
    router.replace({ path: `/notes/${filePath}` });

    try {
        const content = await fetchNoteContentRaw(filePath);
        noteContent.value = content;
    } catch (err: any) {
        console.error("加载笔记内容失败:", err);
        contentError.value = err.message || "读取笔记失败";
    } finally {
        contentLoading.value = false;
    }
}

/**
 * 处理文件选择事件（从 FileTree 组件传来）
 */
function onFileSelect(filePath: string) {
    loadNote(filePath);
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

                <!-- 文件树加载中 -->
                <div v-if="treeLoading" class="sidebar-status">
                    <div class="loading-spinner"></div>
                    <span>正在读取笔记仓库...</span>
                </div>

                <!-- 文件树加载失败 -->
                <div v-else-if="treeError" class="sidebar-status sidebar-error">
                    <span>{{ treeError }}</span>
                    <button class="retry-btn" @click="loadTree">重试</button>
                </div>

                <!-- 正常显示文件树 -->
                <div v-else class="sidebar-tree">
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
                                <span class="stat-number">{{
                                    treeNodes.length ? "GitHub" : "—"
                                }}</span>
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
                        @click="loadNote(activeFilePath!)"
                    >
                        重试
                    </button>
                </div>

                <!-- 正常显示笔记内容 -->
                <article v-else-if="noteContent" class="note-article">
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
