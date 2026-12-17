<script setup lang="ts">
import { onMounted, ref } from "vue";
import { library, type Site } from "@/api/library";
import { useSystemStore } from "@/store/system";
import DataManagement from "@/components/common/DataManagement.vue";

const system = useSystemStore();
const draft = ref<Site>();
const error = ref("");
const saved = ref(false);
const busy = ref(false);

async function loadSite() {
    saved.value = false;
    error.value = "";
    try {
        draft.value = await library.site();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "设置读取失败";
    }
}
onMounted(loadSite);

async function save() {
    if (!draft.value || busy.value) return;
    busy.value = true;
    error.value = "";
    saved.value = false;
    const data = draft.value;
    try {
        await system.saveSite({ ...data, siteLogo: data.siteLogo || null, siteStartedAt: data.siteStartedAt || null });
        saved.value = true;
    } catch (e) {
        error.value = e instanceof Error ? e.message : "保存失败";
    } finally {
        busy.value = false;
    }
}
</script>
<template>
    <form class="panel account-form max-w-2xl mx-auto" @submit.prevent="save" @input="saved = false">
        <h2 class="ribbon"><i class="sprite ball"></i>站点设置</h2>
        <template v-if="draft">
            <label>站点名称<input v-model.trim="draft.siteName" maxlength="64" required></label>
            <label>站点简介<textarea class="pixel-input" v-model="draft.siteDescription" maxlength="300"></textarea></label>
            <label>首页公告<textarea class="pixel-input" v-model="draft.announcement" maxlength="500"></textarea></label>
            <label>站点图标地址<input type="url" v-model.trim="draft.siteLogo" placeholder="https://"></label>
            <label>建站日期<input type="date" v-model="draft.siteStartedAt"></label>
            <label>GitHub 主页<input type="url" v-model.trim="draft.githubUrl" required></label>
            <h3 class="ribbon">访客默认设置</h3>
            <label>页面背景<select v-model="draft.defaultBackground">
                <option value="classic">纯色</option><option value="town">城镇</option>
            </select></label>
            <label><span><input type="checkbox" v-model="draft.defaultMusic"> 首次互动后播放背景音乐</span></label>
            <small>访客在本机保存的偏好优先。</small>
            <h3 class="ribbon">友情链接</h3>
            <div v-for="(friend, i) in draft.friends" :key="i" class="flex gap-2 flex-wrap items-end">
                <label class="flex-1">名称<input v-model.trim="friend.name" required></label>
                <label class="flex-1">网址<input type="url" v-model.trim="friend.url" required></label>
                <button type="button" class="pixel-btn-small" @click="draft.friends.splice(i, 1); saved = false">移除</button>
            </div>
            <button type="button" class="pixel-btn-small" :disabled="draft.friends.length >= 50"
                @click="draft.friends.push({ name: '', url: '' }); saved = false">+ 添加友链</button>
            <button class="pixel-btn pixel-btn-blue" :disabled="busy">保存站点设置</button>
        </template>
        <p v-if="saved" role="status">设置已保存</p>
        <p v-if="error" role="alert">{{ error }}</p>
    </form>
    <DataManagement class="max-w-2xl mx-auto mt-6" @changed="loadSite" />
</template>
