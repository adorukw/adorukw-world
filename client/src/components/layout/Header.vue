<script setup lang="ts">
import { useSystemStore } from "@/store/system";
import { ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { navItems } from "@/constants";

const system = useSystemStore();
const route = useRoute();
const router = useRouter();
const open = ref(false);
const keyword = ref("");

watch(() => route.query.q, q => {
    if (route.name === "Search") {
        keyword.value = typeof q === "string" ? q : "";
    }
}, { immediate: true });

function search() {
    open.value = false;
    const q = keyword.value.trim();
    router.push({ name: "Search", query: q ? { q } : {} });
}
</script>

<template>
    <div v-if="system.info?.isolated" class="speech text-center">开发环境 · 独立内容库和账户</div>
    <header class="mast" @keydown.esc="open = false">
        <div class="wrap bar">
            <router-link class="brand" to="/" @click="open = false">
                <img v-if="system.site?.siteLogo" :src="system.site.siteLogo" width="24" height="24" alt="">
                <span class="truncate max-w-[28vw]">{{ system.name }}</span>
            </router-link>
            <nav id="routes" :class="{ open }" aria-label="栏目">
                <router-link v-for="item in navItems" :key="item.path" :to="item.path" @click="open = false">
                    {{ item.name }}
                </router-link>
            </nav>
            <form class="site-search" role="search" aria-label="全站搜索" @submit.prevent="search">
                <input type="search" v-model="keyword" aria-label="全站搜索" placeholder="全站搜索"
                    enterkeyhint="search" @focus="open = false">
                <button type="submit" aria-label="搜索">
                    <svg width="20" height="20" viewBox="0 0 10 10" fill="currentColor" aria-hidden="true">
                        <path fill-rule="evenodd" d="M2 0h4v1h1v1h1v4H7v1H6v1H2V7H1V6H0V2h1V1h1zM2 2v4h4V2z"/>
                        <path d="M6 6h2v1h1v1h1v2H8V9H7V8H6z"/>
                    </svg>
                </button>
            </form>
            <button class="menu" aria-label="导航菜单" aria-controls="routes" :aria-expanded="open" @click="open = !open">START</button>
        </div>
    </header>
</template>
