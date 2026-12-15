<script setup lang="ts">

defineProps<{
    name: string;
    color?: string;
    count?: number;
    active?: boolean;
}>();

</script>
<template>
    <span class="tag" :class="{ active }" :style="{ '--marker': color }">
        #{{ name }} <span v-if="count">({{ count }})</span>
    </span>
</template>
