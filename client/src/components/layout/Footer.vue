<template>
    <footer class="site-foot">
        <div class="wrap">
            <span>© 2026 AdoruWorld</span>
            <span>已运行 {{ formattedUptime }}</span>
            <a v-for="link in socialLinks" :key="link.name" :href="link.url" target="_blank" rel="noopener">{{ link.name }} ↗</a>
        </div>
    </footer>
</template>
<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from "vue";
import { systemApi } from "@/api";
import { socialLinks } from "@/constants/index";

const launchDate = ref<Date>(new Date("2026-01-01T00:00:00Z"));

const getLaunchDate = async () => {
    const response = await systemApi.systemInfo();
    launchDate.value = new Date(response.launch_date);
};

onMounted(async () => {
    await getLaunchDate();
});

const uptimeSeconds = ref(0);
let uptimeTimer: number | null = null;

const calculateUptime = () => {
    const now = new Date();
    const diffInSeconds = Math.floor(
        (now.getTime() - launchDate.value.getTime()) / 1000,
    );
    uptimeSeconds.value = diffInSeconds;
};

const formattedUptime = computed(() => {
    const seconds = uptimeSeconds.value;

    const days = Math.floor(seconds / (24 * 60 * 60));
    const hours = Math.floor((seconds % (24 * 60 * 60)) / (60 * 60));
    const minutes = Math.floor((seconds % (60 * 60)) / 60);
    const secs = seconds % 60;

    if (days > 0) {
        return `${days}天 ${hours.toString().padStart(2, "0")}小时 ${minutes.toString().padStart(2, "0")}分 ${secs.toString().padStart(2, "0")}秒`;
    } else if (hours > 0) {
        return `${hours}小时 ${minutes.toString().padStart(2, "0")}分 ${secs.toString().padStart(2, "0")}秒`;
    } else if (minutes > 0) {
        return `${minutes}分 ${secs.toString().padStart(2, "0")}秒`;
    } else {
        return `${secs}秒`;
    }
});

onMounted(() => {
    calculateUptime();
    uptimeTimer = window.setInterval(() => {
        calculateUptime();
    }, 1000);
});

onUnmounted(() => {
    if (uptimeTimer) {
        clearInterval(uptimeTimer);
        uptimeTimer = null;
    }
});
</script>
