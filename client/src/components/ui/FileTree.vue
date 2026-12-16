<script setup lang="ts">
import { ref } from "vue";
import type { NoteTreeNode } from "@/api/notes";

const props = defineProps<{
    nodes: NoteTreeNode[];
    activePath: string | null;
    level?: number;
}>();

const emit = defineEmits<{
    select: [path: string];
}>();

// 记录每个目录的展开/折叠状态（用路径做 key）
const expandedDirs = ref<Set<string>>(new Set());

// 默认展开第一层目录
const defaultExpanded = new Set<string>();
if (props.nodes.length > 0) {
    for (const node of props.nodes) {
        if (node.type === "dir") {
            defaultExpanded.add(node.path);
        }
    }
}
// 只在首次加载时设置默认展开
if (expandedDirs.value.size === 0 && props.level === 0) {
    expandedDirs.value = defaultExpanded;
}

function toggleDir(path: string) {
    if (expandedDirs.value.has(path)) {
        expandedDirs.value.delete(path);
    } else {
        expandedDirs.value.add(path);
    }
    // 触发响应式更新
    expandedDirs.value = new Set(expandedDirs.value);
}

function handleSelect(node: NoteTreeNode) {
    if (node.type === "file") {
        emit("select", node.filePath || node.path);
    } else {
        toggleDir(node.path);
    }
}

</script>

<template>
    <ul
        class="file-tree"
        :style="{ paddingLeft: level && level > 0 ? '16px' : '0' }"
    >
        <li v-for="node in nodes" :key="node.path" class="file-tree-item">
            <!-- 目录节点 -->
            <button
                v-if="node.type === 'dir'"
                class="tree-node dir-node" :aria-expanded="expandedDirs.has(node.path)"
                :class="{ 'is-expanded': expandedDirs.has(node.path) }"
                @click="toggleDir(node.path)"
                @keydown.right.exact.prevent.stop="expandedDirs.add(node.path)"
                @keydown.left.exact.prevent.stop="expandedDirs.delete(node.path)"
            >
                <span class="toggle-icon">{{
                    expandedDirs.has(node.path) ? "▼" : "▶"
                }}</span>
                <i class="sprite folder"></i>
                <span class="node-name">{{ node.name }}</span>
                <span class="node-count">{{
                    node.children.filter((c) => c.type === "file").length
                }}</span>
            </button>

            <!-- 文件节点 -->
            <button
                v-else
                class="tree-node file-node clickable"
                :class="{
                    'is-active': activePath === (node.filePath || node.path),
                }"
                @click="handleSelect(node)"
            >
                <span class="toggle-icon" style="visibility: hidden">▶</span>
                <i class="sprite book"></i>
                <span class="node-name">{{
                    node.name.replace(/\.md$/, "")
                }}</span>
            </button>

            <!-- 递归渲染子目录 -->
            <FileTree
                v-if="node.type === 'dir' && expandedDirs.has(node.path)"
                :nodes="node.children"
                :active-path="activePath"
                :level="(level || 0) + 1"
                @select="(path: string) => emit('select', path)"
            />
        </li>
    </ul>
</template>
