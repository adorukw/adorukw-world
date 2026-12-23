<script setup lang="ts">
import type { DexCardData } from "../types";
defineProps<{ entry: DexCardData }>();
</script>

<template>
    <div v-if="entry.progress != null" class="progress-strip">
        <div v-if="entry.progressTotal" class="dex-meter" aria-hidden="true">
            <span :style="{ width: entry.progress / entry.progressTotal * 100 + '%' }"></span>
        </div>
        <span>进度 {{ entry.progress }}{{ entry.progressTotal ? '/' + entry.progressTotal : '' }} {{ entry.progressUnit }}</span>
    </div>
</template>

<style scoped>
.progress-strip { display: flex; flex-wrap: wrap; margin: 8px 10px 0; gap: 6px; align-items: center; font-size: 14px; overflow-wrap: anywhere }
.progress-strip .dex-meter { flex: 1 1 44px }
.progress-strip .dex-meter span { background: #58c878; box-shadow: inset 0 3px #389860 }
</style>
