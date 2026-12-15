<template>
    <div class="min-h-screen flex flex-col">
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
