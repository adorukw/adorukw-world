<script setup lang="ts">
import { onMounted, onUnmounted, ref } from "vue";
import { navItems } from "@/constants";

const descriptions: Record<string, string> = {
    "/notes": "翻阅我的学习笔记。",
    "/dex": "看看我收藏的作品。",
    "/archive": "按日期和分类查找文章。",
    "/project": "浏览项目与代码仓库。",
    "/admin": "管理文章、图鉴和媒体文件。",
};
const menu = [
    { name: "冒险日志", path: "#journal", hint: "阅读最新和精选文章。" },
    ...navItems.filter(item => item.path !== "/").map(item => ({
        ...item, hint: descriptions[item.path],
    })),
    { name: "搜索", path: "/search", hint: "查找站内的内容。" },
    { name: "训练家卡", path: "#trainer", hint: "查看训练家和站点记录。" },
];
const current = ref(0);
const scene = ref<HTMLElement>();
const nav = ref<HTMLElement>();

function openSection(id: string) {
    const section = document.getElementById(id.slice(1));
    section?.focus({ preventScroll: true });
    section?.scrollIntoView();
}
function move(e: KeyboardEvent) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.defaultPrevented) return;
    const bounds = scene.value?.getBoundingClientRect();
    if (!bounds || bounds.bottom < window.innerHeight * 0.8) return;
    if (e.target !== document.body && !nav.value?.contains(e.target as Node)) return;

    const anchors = nav.value?.querySelectorAll("a");
    if (!anchors) return;
    if (e.key === "Enter" && e.target === document.body) {
        anchors[current.value]?.click();
    } else if (e.key === "ArrowUp" || e.key === "ArrowDown") {
        e.preventDefault();
        current.value = (current.value + (e.key === "ArrowUp" ? -1 : 1) + menu.length) % menu.length;
        anchors[current.value]?.focus({ preventScroll: true });
    }
}
onMounted(() => window.addEventListener("keydown", move));
onUnmounted(() => window.removeEventListener("keydown", move));
</script>

<template>
    <section class="town" ref="scene" aria-label="真新镇">
        <div class="map-stage" aria-hidden="true">
            <i class="actor red"></i><i class="actor partner"></i><i class="actor neighbor"></i>
        </div>
        <h1 class="town-name"><i class="sprite ball"></i>AdoruWorld</h1>
        <nav class="start-menu frame" ref="nav" aria-label="主菜单">
            <template v-for="(item, index) in menu" :key="item.path">
                <a v-if="item.path.startsWith('#')" :href="item.path" :class="{ cursor: current === index }"
                    @mouseenter="current = index" @focus="current = index" @click.prevent="openSection(item.path)">
                    {{ item.name }}
                </a>
                <router-link v-else :to="item.path" :class="{ cursor: current === index }"
                    @mouseenter="current = index" @focus="current = index">{{ item.name }}</router-link>
            </template>
        </nav>
        <button class="speech" @click="nav?.querySelectorAll('a')[current]?.click()">
            <span>欢迎来到真新镇！</span>
            <span aria-live="polite">{{ menu[current]?.hint }}<i class="caret"></i></span>
        </button>
    </section>
</template>
