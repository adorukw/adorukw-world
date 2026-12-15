<script setup lang="ts">
import { computed } from "vue";
import type { DexResponse } from "@/types";
import { dexCategories, dexStatuses } from "@/constants";

interface Props {
    entry: DexResponse;
    index: number;
    viewMode: "grid" | "list";
}

const props = defineProps<Props>();

const formattedIndex = computed(() => String(props.index + 1).padStart(3, "0"));
const categoryInfo = computed(() =>
    dexCategories.find((category) => category.id === props.entry.category),
);
const statusInfo = computed(() =>
    dexStatuses.find((status) => status.id === props.entry.status),
);

</script>
<template>
    <router-link class="dex-slot panel" :class="viewMode === 'list' ? 'row-slot' : ''" :to="'/dex/' + entry.slug">
        <img v-if="entry.coverImage" :src="entry.coverImage" :alt="entry.title" loading="lazy">
        <div class="slot-copy">
            <div class="meta">No.{{ formattedIndex }} · {{ categoryInfo?.name }}</div>
            <h3>{{ entry.title }}</h3>
            <p v-if="viewMode === 'list'">{{ entry.creator }} {{ entry.year }} {{ entry.originalTitle }}</p>
            <div class="meta"><span class="tag">{{ statusInfo?.name }}</span>
                <span v-if="entry.rating">★ {{ entry.rating }}/5</span>
            </div>
        </div>
    </router-link>
</template>
