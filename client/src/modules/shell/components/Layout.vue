<template>
    <div class="min-h-screen flex flex-col" :data-background="settings.background">
        <div v-if="settings.background === 'town'" class="city-backdrop" aria-hidden="true">
            <div class="town-map" :data-town="townForRoute(String($route.name)).id"></div>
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
import { townForRoute } from "@/shared/config/towns";
import { useSettingsStore } from "../store/settings";

const settings = useSettingsStore();
</script>
