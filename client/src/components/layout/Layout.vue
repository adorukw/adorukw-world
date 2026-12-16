<template>
    <div class="min-h-screen flex flex-col">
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
</script>
