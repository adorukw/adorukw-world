<script setup lang="ts">
import { confirmAction, formatDate } from "@/shared/utils/feedback";
import { computed, onMounted, ref } from "vue";
import { dexApi } from "@/modules/dex/api";
import { library, type Kind, type Revision, type Entry, type DexLog, type Usage } from "@/modules/library/api";
import type { Row } from "../composables/useAdminTable";

const props = defineProps<{ item: Row; kind: Kind }>();
const emit = defineEmits(["close", "changed"]);
const dialog = ref<HTMLDialogElement>();
const busy = ref(false);
const ready = ref(false);
const error = ref("");
const message = ref("");
const entries = ref<Entry[]>([]);
const selected = ref<string[]>([]);
const revisions = ref<Revision[]>([]);
const logs = ref<DexLog[]>([]);
const usage = ref<Usage>();
const keyword = ref("");
const logDate = ref(new Date().toLocaleDateString("sv-SE"));
const content = ref("");
const progress = ref<number | "">("");
const matches = computed(() => entries.value.filter(row => row.title.toLowerCase().includes(keyword.value.trim().toLowerCase())));

async function run(action: () => Promise<void>) {
    if (busy.value) return;
    busy.value = true;
    error.value = message.value = "";
    try {
        await action();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "操作失败";
    } finally {
        busy.value = false;
    }
}

async function load() {
    const id = props.item.id;
    if (props.kind === "posts") {
        [entries.value, selected.value, revisions.value] = await Promise.all([
            dexApi.archives(), library.selected(id), library.history(id),
        ]);
    } else if (props.kind === "dex") {
        logs.value = await library.logs(props.item.slug!);
    } else {
        usage.value = await library.usage(id);
    }
    ready.value = true;
}

onMounted(() => {
    dialog.value?.showModal();
    void run(load);
});

async function saveLinks() {
    await library.link(props.item.id, selected.value);
    message.value = "已保存关联";
}

async function revert(id: string) {
    if (!await confirmAction("恢复此版本的标题和正文？当前版本也会保存到历史中。")) return;
    await library.revert(props.item.id, id);
    emit("changed");
    dialog.value?.close();
}

async function addLog() {
    const log = await library.addLog(props.item.id, {
        logDate: logDate.value, content: content.value, progress: progress.value === "" ? null : progress.value,
    });
    logs.value = [log, ...logs.value].sort((a, b) => b.logDate.localeCompare(a.logDate));
    content.value = "";
    progress.value = "";
}

async function removeLog(id: string) {
    if (!await confirmAction("永久删除这条日志？")) return;
    await library.deleteLog(props.item.id, id);
    logs.value = logs.value.filter(row => row.id !== id);
}
</script>

<template>
    <dialog ref="dialog" class="panel tools" aria-labelledby="tools-title" @close="emit('close')">
        <header class="flex gap-3 items-center justify-between">
            <h2 class="ribbon" id="tools-title">{{ item.title }}</h2>
            <button class="pixel-btn-small" @click="dialog?.close()">关闭</button>
        </header>
        <p v-if="error" role="alert" class="speech">{{ error }}</p>
        <p v-if="message" role="status">{{ message }}</p>
        <p v-if="!ready">{{ busy ? "正在读取…" : "请关闭后重试" }}</p>
        <template v-else-if="kind === 'posts'">
            <h3>关联图鉴 · 已选 {{ selected.length }}</h3>
            <input type="search" class="pixel-input w-full" v-model="keyword" placeholder="查找作品" aria-label="查找作品">
            <div class="choices">
                <label v-for="entry in matches" :key="entry.id">
                    <input type="checkbox" v-model="selected" :value="entry.id"> {{ entry.title }}
                </label>
                <p v-if="!matches.length">{{ entries.length ? "没有匹配的作品" : "请先添加图鉴" }}</p>
            </div>
            <button class="pixel-btn-small pixel-btn-blue" :disabled="busy" @click="run(saveLinks)">保存关联</button>
            <h3>历史版本 · 最近 10 次</h3>
            <p v-if="!revisions.length">修改标题或正文后，旧版本会保存在这里。</p>
            <details v-for="row in revisions" :key="row.id">
                <summary>{{ formatDate(row.createdAt) }}　{{ row.title }}</summary>
                <pre>{{ row.content }}</pre>
                <button class="pixel-btn-small" :disabled="busy" @click="run(() => revert(row.id))">恢复此版本</button>
            </details>
        </template>
        <template v-else-if="kind === 'dex'">
            <h3>公开日志</h3>
            <form @submit.prevent="run(addLog)">
                <label>日期 <input class="pixel-input" type="date" v-model="logDate" required></label>
                <label>当日进度 <input class="pixel-input" type="number" min="0" v-model="progress" placeholder="选填，不改变当前进度"></label>
                <textarea v-model.trim="content" class="pixel-input w-full" rows="4" maxlength="4000" required placeholder="写下感想"></textarea>
                <button class="pixel-btn-small pixel-btn-blue" :disabled="busy || !content">添加日志</button>
            </form>
            <section v-for="log in logs" :key="log.id">
                {{ log.logDate }} {{ log.progress == null ? "" : " · 进度 " + log.progress }}
                <button class="pixel-btn-small pixel-btn-red" :disabled="busy" @click="run(() => removeLog(log.id))">删除日志</button>
                <pre>{{ log.content }}</pre>
            </section>
        </template>
        <template v-else-if="usage">
            <h3>媒体引用（含回收站）</h3>
            <p>文章 {{ usage.posts }}　图鉴 {{ usage.dex }}　分类 {{ usage.categories }}　文章正文 {{usage.inline}}</p>
            <p>原文件名　{{ item.originalName || "未知" }}</p>
            <p>SHA-256　{{ item.fileHash || "暂无" }}</p>
        </template>
    </dialog>
</template>

<style scoped>
.tools { margin: auto; width: min(92vw, 640px); max-height: 85dvh; overflow: auto; padding: 20px; overflow-wrap: anywhere }
.tools::backdrop { background: #18203899 }
.tools > * + *, form > * + * { margin-top: 12px }
h3 { border-bottom: 3px solid var(--outline); font-weight: bold; padding-block: 6px }
.choices { max-height: 24vh; overflow: auto }
label { display: block; padding-block: 4px }
input[type=checkbox] { width: 18px; height: 18px; vertical-align: middle }
summary { cursor: pointer }
pre { white-space: pre-wrap; font: inherit; margin: 10px 0 }
</style>
