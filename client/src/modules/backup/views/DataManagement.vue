<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from "vue";
import { backupApi, type Counts, type Preview, type ImportMode, type ClearScope } from "../api";
import { ApiError } from "@/shared/api/http";
import { useSystemStore } from "@/modules/shell/store/system";
import { useAuthStore } from "@/modules/auth/store";

const system = useSystemStore();
const auth = useAuthStore();
const counts = ref<Counts>();
const action = ref<"import" | "clear" | null>(null);
const file = shallowRef<File>();
const preview = ref<Preview>();
const mode = ref<ImportMode>("append");
const scope = ref<ClearScope>("content");
const confirmation = ref("");
const allowMissing = ref(false);
const busy = ref("");
const message = ref("");
const error = ref("");

const labels: Record<string, string> = {
    posts: "文章", dexs: "图鉴", medias: "媒体", postRevisions: "历史版本", dexLogs: "图鉴日志",
    postCategories: "文章分类", postTags: "文章标签", dexGenres: "图鉴题材", mediaTags: "媒体标签", siteSettings: "站点设置",
};
const phrase = computed(() => action.value === "clear" ? "清空数据" : mode.value === "replace" ? "覆盖导入" : "");
const ready = computed(() => counts.value && !busy.value && (action.value === "clear" || preview.value)
    && (!preview.value?.missingFiles || allowMissing.value) && confirmation.value === phrase.value);

function reset(next: typeof action.value = null) {
    action.value = next;
    confirmation.value = error.value = message.value = "";
    file.value = preview.value = undefined;
    allowMissing.value = false;
    mode.value = "append";
    scope.value = "content";
}

async function run(status: string, task: () => Promise<void>) {
    if (busy.value) return;
    busy.value = status;
    error.value = message.value = "";
    try {
        await task();
    } catch (e) {
        if (e instanceof ApiError && (e.status === 401 || e.status === 403)) await auth.refresh();
        error.value = e instanceof Error ? e.message : "操作失败，请重试";
    } finally {
        busy.value = "";
    }
}

function refresh() {
    return run("读取站点数据…", async () => { counts.value = await backupApi.counts(); });
}
onMounted(refresh);

function download() {
    return run("正在打包备份…", async () => {
        const {missing,large} = await backupApi.download();
        message.value = missing
            ? `已请求下载 ZIP 备份。缺少 ${missing} 个本地文件，已保留引用，请检查上传目录。`
            : "已请求下载 ZIP 备份，请妥善保存其中的私密内容。";
        if (large) message.value += " 此备份超出网页恢复限制，请使用命令行导入。";
    });
}

function chooseFile(event: Event) {
    const input = event.target as HTMLInputElement;
    const selected = input.files?.[0];
    if (!selected) return;
    input.value = "";
    reset("import");
    file.value = selected;
    return run("正在检查备份…", async () => {
        if (system.info && selected.size > system.info.maxBackupBytes) throw new Error("超出网页恢复限制，请使用命令行导入");
        preview.value = await backupApi.preview(selected);
    });
}

async function apply() {
    if (!ready.value) return;
    const clearing = action.value === "clear";
    await run(clearing ? "正在清空…" : "正在导入…", async () => {
        if (clearing) {
            await backupApi.clear(scope.value, confirmation.value);
        } else if (file.value && preview.value) {
            await backupApi.restore(file.value, preview.value.digest, mode.value, confirmation.value, allowMissing.value);
        } else return;
        const siteChanged = clearing ? scope.value === "all" : !!preview.value?.counts.siteSettings || mode.value === "replace";
        reset();
        counts.value = undefined;
        message.value = clearing ? "已清空所选数据。" : "备份导入成功。";
        if (siteChanged) await system.load();
        counts.value = await backupApi.counts();
    });
}
</script>

<template>
    <section class="panel data-panel" aria-labelledby="data-title" :aria-busy="!!busy">
        <header>
            <h2 class="ribbon" id="data-title"><i class="sprite folder"></i>站点数据</h2>
            <span>管理员 · 含回收站</span>
        </header>
        <dl v-if="counts" class="totals">
            <div v-for="key in ['posts', 'dexs', 'medias']" :key="key">
                <dt>{{ labels[key] }}</dt><dd>{{ counts[key] }}</dd>
            </div>
        </dl>
        <p v-if="counts">另有 {{ counts.postCategories }} 个文章分类、{{ counts.postTags }} 个文章标签、{{ counts.dexGenres }} 个图鉴题材和 {{ counts.mediaTags }} 个媒体标签。</p>
        <p>备份包含站点设置和私密内容，请妥善保管。账户和本机偏好独立保存。</p>
        <div class="commands">
            <button class="pixel-btn-small pixel-btn-green" :disabled="!!busy" @click="download">导出数据</button>
            <button class="pixel-btn-small pixel-btn-blue" :disabled="!!busy || !counts" :aria-expanded="action === 'import'"
                @click="reset(action === 'import' ? null : 'import')">导入数据</button>
            <button class="pixel-btn-small pixel-btn-red" :disabled="!!busy || !counts" :aria-expanded="action === 'clear'"
                @click="reset(action === 'clear' ? null : 'clear')">清空数据</button>
        </div>
        <form v-if="action" @submit.prevent="apply">
            <fieldset :disabled="!!busy">
                <legend>{{ action === "import" ? "从 ZIP 备份导入" : "选择清空范围" }}</legend>
                <template v-if="action === 'import'">
                    <p v-if="system.info">网页上传上限 {{ (system.info.maxBackupBytes / 1048576).toFixed(1) }} MiB，代理可能另有限制。更大备份请使用命令行。</p>
                    <label class="file-picker">
                        <input type="file" accept=".zip,application/zip" aria-label="选择 ZIP 备份" @change="chooseFile">
                        <span class="key">{{ file ? "重新选择" : "选择备份" }}</span>
                        <span>{{ file?.name ?? "选择文件后先预览" }}</span>
                    </label>
                    <template v-if="preview">
                        <p>备份内有 {{ preview.files }} 个本地文件，记录数如下。</p>
                        <dl class="breakdown">
                            <div v-for="(label, key) in labels" :key="key">
                                <dt>{{ label }}</dt><dd>{{ preview.counts[key] }}</dd>
                            </div>
                        </dl>
                        <label v-if="preview.missingFiles" class="warning">
                            <input v-model="allowMissing" type="checkbox">
                            备份缺少 {{ preview.missingFiles }} 个本地文件，图片或附件可能无法访问。我确认保留这些引用并继续。
                        </label>
                        <label>导入方式
                            <select v-model="mode" @change="confirmation = ''">
                                <option value="append">追加到当前站点</option>
                                <option value="replace">覆盖当前站点</option>
                            </select>
                        </label>
                        <p v-if="mode === 'append'">记录冲突或同名文件内容不同时，整次导入会取消。</p>
                        <p v-else class="warning">将替换所有站点记录、分类标签、设置和同路径的媒体文件。请先导出当前数据。</p>
                    </template>
                </template>
                <template v-else>
                    <select v-model="scope" aria-label="清空范围" @change="confirmation = ''">
                        <option value="content">仅清空内容，保留分类标签和设置</option>
                        <option value="all">清空全部站点记录</option>
                    </select>
                    <p class="warning">永久删除文章、图鉴、媒体记录、历史、日志及回收站内容。<strong v-if="scope === 'all'">分类、标签、题材和站点设置也会删除。</strong>请先导出备份。</p>
                    <p>保留账户和上传原文件。已有文件链接仍可访问。</p>
                </template>
                <label v-if="phrase">输入「{{ phrase }}」确认操作
                    <input v-model="confirmation" autocomplete="off" :placeholder="phrase" required>
                </label>
                <div class="actions">
                    <button type="button" class="pixel-btn-small" @click="reset()">取消</button>
                    <button type="submit" class="pixel-btn-small" :class="phrase ? 'pixel-btn-red' : 'pixel-btn-blue'" :disabled="!ready">
                        {{ action === "clear" ? "确认清空" : "确认导入" }}
                    </button>
                </div>
            </fieldset>
        </form>
        <p v-if="busy || message" role="status">{{ busy || message }}</p>
        <p v-if="error" role="alert" class="warning">{{ error }}
            <button v-if="!counts" class="pixel-btn-small" :disabled="!!busy" @click="refresh">重试</button>
        </p>
    </section>
</template>

<style scoped>
.data-panel { --window: url("../../../assets/firered/frame-blue.png"); padding: 6px 16px 12px; font-size: 16px; overflow-wrap: anywhere }
.data-panel, fieldset { display: grid; gap: 12px; min-width: 0; grid-template-columns: minmax(0, 1fr) }
header, .actions, dl > div, .file-picker { display: flex; gap: 8px; align-items: center; justify-content: space-between }
header { flex-wrap: wrap; padding-bottom: 10px; border-bottom: 2px dashed #a5c6d6 }
header span { color: var(--text) }
h2 { padding: 0 }
.totals, .commands, .breakdown { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px }
.totals { background: #e0f0f0; padding: 9px; box-shadow: inset 0 -3px #a5c6d6; color: #315a9c }
.totals > div { justify-content: center; flex-wrap: wrap }
dd { font-size: 19px; color: var(--ink); text-shadow: var(--letter) }
form { border-top: 2px dashed #a5c6d6; padding-top: 12px; min-width: 0 }
fieldset { margin: 0; padding: 0; border: none }
legend { font-size: 19px; color: #315a9c; margin-bottom: 10px }
.breakdown { grid-template-columns: 1fr 1fr; column-gap: 20px }
.breakdown > div { border-bottom: 1px dashed #a5c6d6 }
.file-picker { position: relative; justify-content: flex-start; cursor: pointer }
.file-picker input[type=file] { position: absolute; inset: 0; opacity: 0; cursor: pointer; height: 100% }
.file-picker:focus-within .key { outline: 2px solid var(--bar) }
.file-picker .key { flex: none; padding-block: 5px 8px }
input:not([type=checkbox]), select { width: 100%; min-width: 0; margin-top: 4px }
input[type=checkbox] { width: 18px; height: 18px; vertical-align: middle }
.actions { justify-content: end }
.warning { color: #9c3129 }
button:disabled { opacity: .55; cursor: not-allowed }
@media (max-width: 540px) {
    .data-panel { padding: 6px; font-size: 15px }
    .commands { gap: 4px }
    .commands button { padding-inline: 2px; font-size: 15px }
    .totals { gap: 2px; padding-inline: 4px }
}
</style>
