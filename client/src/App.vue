<script setup lang="ts">
import { provide, reactive, ref } from "vue";
import soundtrack from "./assets/audio/未白镇.mp3";

const player = ref<HTMLAudioElement>();
const music = reactive({
    playing: false,
    toggle() {
        const audio = player.value;
        if (!audio) return;
        if (audio.paused) audio.play().catch(() => { music.playing = false; });
        else audio.pause();
    },
});
provide("music", music);
</script>

<template>
    <audio ref="player" loop preload="none" :src="soundtrack"
        @playing="music.playing = true" @pause="music.playing = false" />
    <router-view />
</template>
