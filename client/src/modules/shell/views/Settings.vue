<script setup lang="ts">
import { ref } from "vue";
import Layout from "../components/Layout.vue";
import MusicToggle from "@/shared/components/ui/MusicToggle.vue";
import { options, playTone } from "@/shared/utils/feedback";
import { towns } from "@/shared/config/towns";
import { useSettingsStore } from "../store/settings";

const settings = useSettingsStore();
const showMaps = ref(false);
const backgrounds = [
    { id: "classic", label: "纯色", detail: "各页原有配色" },
    { id: "town", label: "城镇", detail: "随栏目切换" },
] as const;
</script>

<template>
    <Layout>
        <div class="wrap settings-page">
            <header class="route-title">
                <h1><i class="sprite" data-route="/settings"></i>设置</h1>
            </header>
            <section class="panel">
                <h2 class="ribbon" id="background-label"><i class="sprite folder"></i>页面背景</h2>
                <div class="background-options" role="radiogroup" aria-labelledby="background-label">
                    <label v-for="option in backgrounds" :key="option.id" class="background-choice">
                        <input type="radio" name="background" class="sr-only" :value="option.id"
                            :checked="settings.background === option.id" @change="settings.setBackground(option.id)">
                        <span class="background-preview" aria-hidden="true">
                            <span v-if="option.id === 'town'" class="map-preview">
                                <span v-for="town in towns.slice(0, 4)" :key="town.id">
                                    <span class="town-map" :data-town="town.id"></span>
                                </span>
                            </span>
                            <span v-else class="classic-preview"></span>
                        </span>
                        <span class="background-label" :class="{ cursor: settings.background === option.id }">
                            {{ option.label }}
                        </span>
                        <span class="background-detail">{{ option.detail }}</span>
                    </label>
                </div>
                <button class="map-toggle" :aria-expanded="showMaps" aria-controls="towns" @click="showMaps = !showMaps">
                    {{ showMaps ? '收起城镇全景' : '查看各栏目城镇全景' }}
                </button>
                <div id="towns" v-if="showMaps" class="town-gallery">
                    <figure v-for="town in towns" :key="town.id">
                        <div class="town-map" :data-town="town.id"></div>
                        <figcaption>{{ $router.resolve({ name: town.routes[0] }).meta.title }} · {{ town.name }}</figcaption>
                    </figure>
                </div>
                <div class="music-settings">
                    <h2 class="ribbon"><i class="sprite ball"></i>背景音乐</h2>
                    <span>未白镇</span>
                    <MusicToggle class="key" />
                </div>
            </section>
            <section class="panel aw-stack aw-panel">
                <h2 class="ribbon"><i class="sprite ball"></i>声音与演出</h2>
                <label class="aw-row">音乐音量 <input type="range" min="0" max="100" v-model.number="options.musicVolume"> {{ options.musicVolume }}%</label>
                <label><input type="checkbox" v-model="options.effects" @change="playTone('save')"> 按键与存档音效</label>
                <label class="aw-row">音效音量 <input type="range" min="0" max="100" v-model.number="options.effectsVolume" @change="playTone('select')"> {{ options.effectsVolume }}%</label>
                <label><input type="checkbox" v-model="options.motion"> 页面过渡与精灵动画</label>
                <label><input type="checkbox" v-model="options.typewriter"> 确认对话逐字显示</label>
                <label>城镇光照 <select class="pixel-input" v-model="options.night">
                    <option value="auto">跟随本地时间</option><option value="day">白天</option><option value="night">夜晚</option>
                </select></label>
            </section>
            <div class="speech" role="status">
                <span>{{ settings.background === 'town' ? '不同栏目显示不同的城镇。' : '各页沿用原有配色和纹理。' }}</span>
                <span>{{ settings.persistent ? '背景和音乐偏好会保存在当前浏览器。' : '浏览器无法保存设置，本次选择仅在刷新前有效。' }}</span>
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
.settings-page .panel { --window: url("../../../assets/firered/frame-blue.png"); padding: 6px 16px 10px }
.settings-page .panel > .ribbon {
    border-bottom: 2px dashed #a5c6d6;
    padding: 4px 0 12px;
    margin-bottom: 12px;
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
.background-preview > span { aspect-ratio: 2 / 1 }
.classic-preview {
    display: block;
    background: url("../../../assets/firered/stripe.png") 0 0 / 8px 16px;
    image-rendering: pixelated;
}
.map-preview {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    grid-template-rows: repeat(2, minmax(0, 1fr));
    background: #394a63;
    gap: 2px;
    overflow: hidden;
}
.map-preview > span { display: grid; align-items: center; overflow: hidden }
.map-preview .town-map { width: 100% }
.map-toggle { color: #315a9c; font-size: 16px; padding: 10px 0 }
.map-toggle::before {
    content: "";
    display: inline-block;
    background: var(--cursor) center / contain no-repeat;
    width: 10px;
    height: 14px;
    margin-right: 8px;
}
.map-toggle[aria-expanded=true]::before { transform: rotate(90deg) }
.town-gallery {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;
}
.town-gallery figure { display: grid; grid-template-rows: 1fr auto; align-items: center; background: #394a63; border: 2px solid #394a63 }
.town-gallery .town-map { width: 100% }
.town-gallery figcaption { text-align: center; font-size: 15px; color: white; padding-top: 3px }
.music-settings {
    display: flex;
    align-items: center;
    gap: 10px;
    padding-top: 10px;
    border-top: 2px dashed #a5c6d6;
}
.music-settings .ribbon { padding: 0 }
.music-settings span { color: var(--text); font-size: 16px }
.music-settings .key { margin-left: auto; padding-block: 6px 8px }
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
    .settings-page .ribbon { font-size: 18px; gap: 6px; --size: 24px }
    .town-gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px }
    .town-gallery figcaption { font-size: 13px }
    .music-settings { gap: 6px }
    .music-settings .key { font-size: 16px; padding-inline: 8px }
    .background-options { gap: 10px }
    .background-choice { padding: 4px 4px 10px; border-width: 2px }
    .background-label { font-size: 20px }
    .background-detail { font-size: 14px }
    .settings-page .speech { font-size: 16px }
    .settings-page .speech span { display: block }
}
</style>
