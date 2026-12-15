<script setup lang="ts">
import { ref, inject } from "vue";
import { navItems } from "@/constants";

const open = ref(false);
const music = inject<{ playing: boolean; toggle: () => void }>("music");
</script>

<template>
    <header class="mast" @keydown.esc="open = false">
        <div class="wrap bar">
            <router-link class="brand" to="/"><i class="sprite pack"></i>AdoruWorld</router-link>
            <nav id="routes" :class="{ open }" aria-label="主导航">
                <router-link v-for="item in navItems" :key="item.path" :to="item.path" @click="open = false">
                    <i class="sprite" :data-route="item.path"></i>{{ item.name }}
                </router-link>
            </nav>
            <div class="tools">
                <button v-if="music" class="key" :aria-pressed="music.playing" aria-label="背景音乐" @click="music.toggle">
                    <i class="sprite music"></i>
                </button>
                <router-link class="key" to="/search" aria-label="搜索"><i class="sprite search"></i></router-link>
                <button class="key menu" aria-label="导航菜单" aria-controls="routes" :aria-expanded="open" @click="open = !open">
                    <i class="sprite bars"></i>
                </button>
            </div>
        </div>
    </header>
</template>
