<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";
import SpriteStrip from "@/components/ui/SpriteStrip.vue";
import { navItems } from "@/constants";
import { townForRoute } from "@/config/towns";
import { useSettingsStore } from "@/store";

const settings = useSettingsStore();
const home = townForRoute("Home");
const inCity = computed(() => settings.background === "town");
const townName = computed(() => inCity.value ? home.name : "真新镇");

const descriptions: Record<string, string> = {
    "/posts": "按分类和标签翻阅文章。",
    "/notes": "翻阅我的学习笔记。",
    "/dex": "看看我收藏的作品。",
    "/archive": "按月份查找文章和图鉴。",
    "/project": "浏览项目与代码仓库。",
    "/admin": "管理文章、图鉴和媒体文件。",
    "/settings": "切换页面背景。",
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
const tips = [
    "皮卡！试试方向键！",
    "点训练家看看卡片。",
    "去图鉴看看吧！",
];
const tip = ref(-1);
const hint = computed(() => tips[tip.value] ?? menu[current.value].hint);
const opening = ref(true);
function greet() {
    opening.value = false;
    tip.value = (tip.value + 1) % tips.length;
}
function select(index: number) {
    opening.value = false;
    tip.value = -1;
    current.value = index;
}
const scene = ref<HTMLElement>();
const nav = ref<HTMLElement>();

function openSection(id: string) {
    const section = document.getElementById(id.slice(1));
    section?.focus({ preventScroll: true });
    section?.scrollIntoView();
}
function returnToMenu() {
    select(current.value);
    scene.value?.scrollIntoView({ block: "start" });
    nav.value?.querySelectorAll("a")[current.value]?.focus({ preventScroll: true });
}
defineExpose({ returnToMenu });

function move(e: KeyboardEvent) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.defaultPrevented) return;
    const bounds = scene.value?.getBoundingClientRect();
    if (!bounds || bounds.bottom < window.innerHeight * 0.8) return;
    if (e.target !== document.body && !scene.value?.contains(e.target as Node)) return;

    const anchors = nav.value?.querySelectorAll("a");
    if (!anchors) return;
    if (e.key === "Escape" && tip.value >= 0) {
        returnToMenu();
    } else if (e.key === "Enter" && e.target === document.body) {
        anchors[current.value]?.click();
    } else if (e.key === "ArrowUp" || e.key === "ArrowDown") {
        e.preventDefault();
        select((current.value + (e.key === "ArrowUp" ? -1 : 1) + menu.length) % menu.length);
        anchors[current.value]?.focus({ preventScroll: true });
    }
}
onMounted(() => window.addEventListener("keydown", move));
onUnmounted(() => window.removeEventListener("keydown", move));
</script>

<template>
    <section class="town" ref="scene" :aria-label="townName">
        <div class="map-stage" :class="{ 'town-map': inCity }" :data-town="inCity ? home.id : undefined">
            <SpriteStrip v-if="!inCity" class="flower-bed" name="flowers" />
            <button class="actor red" aria-label="打开训练家卡" @click="openSection('#trainer')">
                <SpriteStrip name="walk" />
            </button>
            <button class="actor partner" aria-label="和皮卡丘说话" @click="greet">
                <SpriteStrip name="turn" />
                <i v-if="tip >= 0" :key="tip" class="reaction" aria-hidden="true">!</i>
            </button>
            <router-link to="/dex" class="actor neighbor" aria-label="查看收藏图鉴" />
        </div>
        <h1 class="town-name"><i class="sprite ball"></i>AdoruWorld</h1>
        <nav class="start-menu frame" ref="nav" aria-label="主菜单">
            <template v-for="(item, index) in menu" :key="item.path">
                <a v-if="item.path.startsWith('#')" :href="item.path" :class="{ cursor: current === index }"
                    @mouseenter="select(index)" @focus="select(index)" @click.prevent="openSection(item.path)">
                    {{ item.name }}
                </a>
                <router-link v-else :to="item.path" :class="{ cursor: current === index }"
                    @mouseenter="select(index)" @focus="select(index)">{{ item.name }}</router-link>
            </template>
        </nav>
        <button class="speech" @click="tip >= 0 ? select(current) : nav?.querySelectorAll('a')[current]?.click()">
            <span class="dialog-line welcome-line" style="--letters: 8">欢迎来到{{ townName }}！</span>
            <span aria-live="polite" aria-atomic="true">
                <span class="dialog-line" :class="{ opening }" :key="hint" :style="{ '--letters': hint.length + 1 }">
                    {{ hint }}<i class="caret"></i>
                </span>
            </span>
        </button>
    </section>
</template>
