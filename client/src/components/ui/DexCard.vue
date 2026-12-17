<script setup lang="ts">
import { computed } from "vue";
import type { DexCardData } from "@/types";
import DexProgress from "@/components/ui/DexProgress.vue";
import { dexCategories, dexStatusName } from "@/constants";
import DexCover from "./DexCover.vue";
import DexRating from "./DexRating.vue";

interface Props {
    entry: DexCardData;
    index: number;
    viewMode: "grid" | "list";
}

const props = defineProps<Props>();

const formattedIndex = computed(() => String(props.index + 1).padStart(3, "0"));
const categoryInfo = computed(() =>
    dexCategories.find((category) => category.id === props.entry.category),
);
</script>
<template>
    <router-link class="dex-slot dex-frame" :class="{ 'row-slot': viewMode === 'list' }"
        :data-category="entry.category" :style="{ '--order': index % 4 }"
        :to="{ name: 'DexDetail', params: { slug: entry.slug }, state: { dexNumber: formattedIndex } }">
        <DexCover :src="entry.coverImage" :alt="entry.coverAlt" />
        <div class="slot-copy">
            <div class="slot-header">
                <span class="dex-number"><i class="dex-ball"></i>No.{{ formattedIndex }}<i v-if="entry.favorite" class="sprite star" title="最爱"></i></span>
                <span class="dex-label">{{ categoryInfo?.name }}</span>
            </div>
            <h3 :title="entry.title">{{ entry.title }}</h3>
            <p v-if="viewMode === 'list'">
                {{ [entry.creator, entry.year, entry.originalTitle].filter(Boolean).join("　") }}
            </p>
            <DexProgress :entry="entry" />
            <div class="slot-footer">
                <span class="dex-status" :data-status="entry.status">{{ dexStatusName(entry.status, entry.category) }}</span>
                <DexRating :rating="entry.rating" />
            </div>
        </div>
    </router-link>
</template>
