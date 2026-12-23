<script setup lang="ts">
import { useRoute } from "vue-router";
import { onMounted, onUnmounted, provide, reactive, ref, watchEffect } from "vue";
import Feedback from "@/shared/components/ui/Feedback.vue";
import { options } from "@/shared/utils/feedback";
import soundtrack from "@/assets/audio/未白镇.mp3";

import { useSystemStore } from "@/modules/shell/store/system";

const system = useSystemStore();
void system.load();
const route = useRoute();
watchEffect(() => {
    document.title = route.meta.title ? route.meta.title + " | " + system.name : system.name;
});
const preference = "adoru-world:music";
let choice: string | null = null;
try {
    choice = localStorage.getItem(preference);
} catch { /* 本次访问使用站点默认值 */ }

const player = ref<HTMLAudioElement>();
watchEffect(()=>{ if(player.value)player.value.volume=options.musicVolume/100; });
const music = reactive({
    playing: false,
    failed: false,
    toggle() {
        const audio = player.value;
        if (!audio) return;
        choice = audio.paused ? "on" : "off";
        try {
            localStorage.setItem(preference, choice);
        } catch { /* 禁用本地存储时仅在当前页面生效 */ }
        music.failed = false;
        if (audio.error) audio.load();
        if (audio.paused) audio.play().catch(error => {
            if (error.name !== "AbortError") music.failed = true;
        });
        else audio.pause();
    },
});
provide("music", music);

function firstGesture(event: Event) {
    if (!system.site && !choice) return;
    stopListening();
    if ((event.target as Element)?.closest?.('[aria-label="背景音乐"]')) return;
    if (choice === "on" || (!choice && system.site?.defaultMusic)) {
        player.value?.play().catch(() => { music.failed = true; });
    }
}
function stopListening() {
    window.removeEventListener("click", firstGesture, true);
    window.removeEventListener("keydown", firstGesture, true);
}
onMounted(() => {
    window.addEventListener("click", firstGesture, true);
    window.addEventListener("keydown", firstGesture, true);
});
onUnmounted(stopListening);
</script>

<template>
    <audio ref="player" loop preload="none" :src="soundtrack"
        @playing="music.playing = true; music.failed = false" @pause="music.playing = false"
        @error="music.playing = false; music.failed = true" />
    <Feedback />
    <router-view />
</template>
