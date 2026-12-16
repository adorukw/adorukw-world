<template>
    <div class="min-h-screen flex flex-col" :data-background="settings.background">
        <div v-if="settings.background === 'celadon'" class="city-backdrop" aria-hidden="true">
            <div class="celadon-map"></div>
        </div>
        <div class="scene-wipe" aria-hidden="true"></div>
        <slot name="opening" />
        <Header />
        <main class="world" :data-page="$route.name">
            <slot />
        </main>
        <Footer />
    </div>
</template>

<script setup lang="ts">
import Header from "./Header.vue";
import Footer from "./Footer.vue";
import { useSettingsStore } from "@/store";

const settings = useSettingsStore();
</script>
