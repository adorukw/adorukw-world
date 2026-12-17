<script setup lang="ts">
defineProps<{ rating: number | null }>();
</script>

<template>
    <span class="dex-rating">
        <i class="sprite star" aria-hidden="true"></i>
        <span class="sr-only">评分</span>
        <span class="dex-meter" aria-hidden="true">
            <span :style="{ width: Math.min(100, Math.max(0, (rating ?? 0) * 10)) + '%' }"></span>
        </span>
        {{ rating ?? '未评' }}
    </span>
</template>
