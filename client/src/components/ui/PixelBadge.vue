<script setup lang="ts">
defineProps<{
    name: string;
    kind?: "category" | "label" | "status";
    color?: string;
    count?: number;
    active?: boolean;
    status?: string;
}>();
</script>

<template>
    <span class="tag" :class="['tag-' + (kind ?? 'label'), { active }]"
        :data-status="status" :style="{ '--marker': color || undefined }">
        <i v-if="kind === 'status'" class="dex-ball" aria-hidden="true"></i>
        <span>{{ name }}</span>
        <span v-if="count != null" class="tag-count">{{ count }}</span>
    </span>
</template>
