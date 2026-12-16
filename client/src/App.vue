<script setup lang="ts">
import { provide, reactive, ref } from "vue";
import soundtrack from "./assets/audio/未白镇.mp3";

import { useSystemStore } from "@/store/system";

void useSystemStore().load();
const player = ref<HTMLAudioElement>();
const music = reactive({
    playing: false,
    failed: false,
    toggle() {
        const audio = player.value;
        if (!audio) return;
        music.failed = false;
        if (audio.error) audio.load();
        if (audio.paused) audio.play().catch(error => {
            if (error.name !== "AbortError") music.failed = true;
        });
        else audio.pause();
    },
});
provide("music", music);
</script>

<template>
    <audio ref="player" loop preload="none" :src="soundtrack"
        @playing="music.playing = true; music.failed = false" @pause="music.playing = false"
        @error="music.playing = false; music.failed = true" />
    <router-view />
</template>
