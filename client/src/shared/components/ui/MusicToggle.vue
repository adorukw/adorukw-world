<script setup lang="ts">
import { inject } from "vue";

const music = inject<{ playing: boolean; failed: boolean; toggle: () => void }>("music");
</script>

<template>
    <button v-if="music" type="button" aria-label="背景音乐" :aria-pressed="music.playing"
        :title="music.failed ? '未能播放，点击重试' : '未白镇'" @click="music.toggle">
        {{ music.failed ? "重试音乐" : music.playing ? "音乐 开" : "音乐 关" }}
    </button>
</template>
