<script setup lang="ts">
import { ref, inject } from "vue";
import { navItems } from "@/constants";
const open = ref(false);
const music = inject<{ playing: boolean; toggle: () => void }>("music");
</script>

<template>
    <header class="mast" @keydown.esc="open = false">
        <div class="wrap bar">
            <router-link class="brand" to="/" @click="open = false">AdoruWorld</router-link>
            <nav id="routes" :class="{ open }" aria-label="栏目">
                <router-link v-for="item in navItems" :key="item.path" :to="item.path" @click="open = false">
                    {{ item.name }}
                </router-link>
                <router-link to="/search" @click="open = false">搜索</router-link>
            </nav>
            <button v-if="music" class="sound" :aria-pressed="music.playing" @click="music.toggle">
                音乐 {{ music.playing ? '开' : '关' }}
            </button>
            <button class="menu" aria-label="导航菜单" aria-controls="routes" :aria-expanded="open" @click="open = !open">START</button>
        </div>
    </header>
</template>
