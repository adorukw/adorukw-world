<script setup lang="ts">
import { ref } from "vue";

defineProps<{ src?: string; alt?: string | null; poster?: boolean }>();
const failed = ref<string>();
</script>

<template>
    <div class="dex-screen" :class="{ 'dex-poster': poster }" :aria-hidden="!alt">
        <div :class="poster ? 'dex-print' : 'dex-rim'">
            <div class="dex-lens">
                <img v-if="src && failed !== src" :src="src" :alt="alt || ''"
                    :loading="poster ? 'eager' : 'lazy'" @error="failed = src">
                <i v-else class="dex-ball"></i>
            </div>
        </div>
    </div>
</template>
