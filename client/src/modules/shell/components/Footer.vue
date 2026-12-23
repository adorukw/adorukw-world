<template>
    <footer class="site-foot">
        <div class="wrap">
            <span>© {{ new Date(now).getFullYear() }} {{ system.name }}</span>
            <span>已运行 {{ formattedUptime }}</span>
            <a v-for="link in links" :key="link.name + link.url" :href="link.url" target="_blank" rel="noopener">{{ link.name }} ↗</a>
        </div>
    </footer>
</template>
<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from "vue";
import { useSystemStore } from "../store/system";
import { socialLinks } from "@/shared/constants/navigation";

const system = useSystemStore();
const links = computed(() => [
    ...socialLinks.map(link => link.name === "GitHub" && system.site ? { ...link, url: system.site.githubUrl } : link),
    ...(system.site?.friends ?? []),
]);
const now = ref(Date.now());
let timer: number | undefined;

onMounted(() => {
    timer = window.setInterval(() => { now.value = Date.now(); }, 1000);
});
onUnmounted(() => window.clearInterval(timer));

const formattedUptime = computed(() => {
    if (!system.launchDate) return "—";
    const seconds = Math.max(0, Math.floor((now.value - system.launchDate) / 1000));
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

</script>
