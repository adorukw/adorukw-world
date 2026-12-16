<script setup lang="ts">
import Layout from "@/components/layout/Layout.vue";
import { useSettingsStore } from "@/store";

const settings = useSettingsStore();
const backgrounds = [
    { id: "classic", label: "纯色", detail: "各页原有配色" },
    { id: "celadon", label: "城镇", detail: "玉虹市" },
] as const;
</script>

<template>
    <Layout>
        <div class="wrap settings-page">
            <header class="route-title">
                <h1><i class="sprite" data-route="/settings"></i>设置</h1>
            </header>
            <fieldset class="panel">
                <legend class="sr-only">页面背景</legend>
                <h2 class="ribbon" aria-hidden="true"><i class="sprite folder"></i>页面背景</h2>
                <div class="background-options">
                    <label v-for="option in backgrounds" :key="option.id" class="background-choice">
                        <input type="radio" name="background" class="sr-only" :value="option.id"
                            :checked="settings.background === option.id" @change="settings.setBackground(option.id)">
                        <span class="background-preview" aria-hidden="true">
                            <span v-if="option.id === 'celadon'" class="celadon-map"></span>
                            <span v-else class="classic-preview"></span>
                        </span>
                        <span class="background-label" :class="{ cursor: settings.background === option.id }">
                            {{ option.label }}
                        </span>
                        <span class="background-detail">{{ option.detail }}</span>
                    </label>
                </div>
            </fieldset>
            <div class="speech" role="status">
                <span>{{ settings.background === 'celadon' ? '当前背景是玉虹市。' : '各页沿用原有配色和纹理。' }}</span>
                <span>{{ settings.persistent ? '背景选择会保存在当前浏览器。' : '浏览器无法保存设置，本次选择仅在刷新前有效。' }}</span>
            </div>
        </div>
    </Layout>
</template>

<style scoped>
.settings-page {
    max-width: clamp(600px, 90svh, 768px);
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 16px;
}
.settings-page .speech { font-size: 18px }
.settings-page .speech span { display: inline }
.settings-page .panel { --window: url("../assets/firered/frame-blue.png"); padding: 8px 16px 20px }
.settings-page .ribbon {
    border-bottom: 2px dashed #a5c6d6;
    padding: 4px 0 12px;
    margin-bottom: 18px;
}
.background-options { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px }
.background-choice {
    display: grid;
    justify-items: center;
    cursor: pointer;
    border: 3px solid #52637b;
    background: #e7eff7;
    box-shadow: inset 0 3px #fff, inset 0 -5px #a5b5ce;
    padding: 8px 8px 14px;
    color: #394a63;
}
.background-choice:hover { border-color: #1863c6 }
.background-choice:has(:checked) {
    background: #fff7bd;
    border-color: #ad5218;
    box-shadow: inset 0 3px #fff, inset 0 -5px #efad42;
}
.background-choice:has(:focus-visible) { outline: 3px solid var(--bar); outline-offset: 3px }
.background-preview { width: 100%; border: 2px solid #394a63; margin-bottom: 10px }
.background-preview > span { display: block; aspect-ratio: 3/2 }
.classic-preview {
    background: url("../assets/firered/stripe.png") 0 0 / 8px 16px;
    image-rendering: pixelated;
}
.background-label {
    position: relative;
    font-size: 24px;
    text-shadow: var(--letter);
}
.background-label.cursor::before { position: absolute; right: calc(100% + 10px); top: 50%; transform: translateY(-50%) }
.background-detail { font-size: 16px; color: #52526b }
@media(max-width: 640px) {
    .settings-page { gap: 12px }
    .settings-page .panel { padding: 6px 8px 14px }
    .settings-page .ribbon { font-size: 20px; margin-bottom: 12px }
    .background-options { gap: 10px }
    .background-choice { padding: 4px 4px 10px; border-width: 2px }
    .background-label { font-size: 20px }
    .background-detail { font-size: 14px }
    .settings-page .speech { font-size: 16px }
    .settings-page .speech span { display: block }
}
</style>
