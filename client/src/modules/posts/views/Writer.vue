<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref, watch, nextTick } from "vue";
import { onBeforeRouteUpdate, onBeforeRouteLeave, useRoute, useRouter } from "vue-router";
import { postApi, postCategoryApi, postTagApi } from "../api";
import { mediaApi } from "@/modules/media/api";
import { notePaths, noteLink } from "@/modules/notes/api";
import { library, type Revision } from "@/modules/library/api";
import type { PostResponse, PostCreate, PostCategoryResponse, PostTagResponse } from "../types";
import { renderMarkdown, handleContentClick } from "@/shared/utils/markdown";
import { announce, confirmAction, formatDate } from "@/shared/utils/feedback";
import { slugify, lineChanges, readDraft } from "../utils/writing";
import { useAuthStore } from "@/modules/auth/store";
import MediaPicker from "@/modules/media/components/MediaPicker.vue";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import Layout from "@/modules/shell/components/Layout.vue";

const auth = useAuthStore(),
    route = useRoute(),
    router = useRouter();
const id = ref(String(route.params.id || ""));
const blank = (): PostCreate => ({
    title: "",
    slug: "",
    description: "",
    content: "",
    coverImage: "",
    categoryId: "",
    tagIds: [],
    sourceUrl: "",
    visibility: "public",
    published: false,
    pinned: false,
    featured: false,
});
const form = ref(blank());
const categories = ref<PostCategoryResponse[]>([]),
    tags = ref<PostTagResponse[]>([]);
const revisions = ref<Revision[]>([]),
    selected = ref("");
const revision = computed(() => revisions.value.find((r) => r.id === selected.value));
const changes = computed(() => lineChanges(revision.value?.content ?? "", form.value.content));
const textarea = ref<HTMLTextAreaElement>();
const mode = ref<"编辑" | "预览" | "双栏">(innerWidth < 800 ? "编辑" : "双栏");
const modes = ["编辑", "双栏", "预览"] as const;
const focus = ref(false),
    busy = ref(false),
    ready = ref(false),
    loading = ref(false),
    error = ref(""),
    saved = ref(""),
    local = ref("");
const published = ref(false),
    modified = ref(""),
    source = ref("");
const preview = ref("");
const words = computed(() => Array.from(form.value.content.trim()).length);
const baseline = ref("");
const dirty = computed(() => ready.value && JSON.stringify(form.value) !== baseline.value);
const owner = auth.user!.id;
const draftKey = computed(() => "adoru:draft:" + owner + ":" + (id.value || "new"));
let writing = 0,
    rendering = 0,
    keepDraft = false;
function persist() {
    clearTimeout(writing);
    if (!ready.value) return;
    try {
        if (dirty.value) {
            keepDraft = false;
            const at = new Date().toISOString();
            localStorage.setItem(draftKey.value, JSON.stringify({ at, form: form.value }));
            local.value = "本机暂存 " + formatDate(at);
        } else if (!keepDraft) {
            localStorage.removeItem(draftKey.value);
            local.value = "";
        }
    } catch {
        local.value = "本机暂存失败，请手动保存";
    }
}
watch(
    form,
    () => {
        if (!ready.value) return;
        clearTimeout(writing);
        writing = window.setTimeout(persist, 500);
    },
    { deep: true },
);
watch([mode, () => form.value.content], () => {
    clearTimeout(rendering);
    if (mode.value !== "编辑")
        rendering = window.setTimeout(() => {
            preview.value = renderMarkdown(form.value.content).html;
        }, 150);
});
function fill(row: PostResponse) {
    form.value = {
        title: row.title,
        slug: row.slug,
        description: row.description ?? "",
        content: row.content,
        coverImage: row.coverImage ?? "",
        sourceUrl: row.sourceUrl ?? "",
        pinned: row.pinned,
        featured: row.featured,
        published: row.published,
        visibility: row.visibility,
        categoryId: row.category.id,
        tagIds: row.tags.map((t) => t.id),
    };
    published.value = row.published;
    modified.value = row.updatedAt;
    baseline.value = JSON.stringify(form.value);
}
async function load() {
    loading.value = true;
    error.value = "";
    try {
        const [cats, labels, row, history] = await Promise.all([
            postCategoryApi.list(),
            postTagApi.list(),
            id.value ? postApi.getById(id.value) : null,
            id.value ? library.history(id.value) : [],
        ]);
        categories.value = cats;
        tags.value = labels;
        revisions.value = history;
        if (row) fill(row);
        else baseline.value = JSON.stringify(form.value);
        keepDraft = false;
        const draft = readDraft<PostCreate>(draftKey.value);
        if (
            draft &&
            typeof draft.form.title === "string" &&
            typeof draft.form.content === "string" &&
            Array.isArray(draft.form.tagIds) &&
            JSON.stringify(draft.form) !== baseline.value
        ) {
            if (
                await confirmAction(
                    "找到 " + formatDate(draft.at) + " 的本机暂存。恢复到编辑区？取消后保留至下次编辑或保存。",
                )
            )
                form.value = draft.form;
            else keepDraft = true;
        }
        ready.value = true;
        persist();
    } catch (e) {
        error.value = (e as Error).message;
    } finally {
        loading.value = false;
    }
}
function changeTitle() {
    if (!id.value && (!form.value.slug || form.value.slug === source.value)) {
        source.value = slugify(form.value.title);
        form.value.slug = source.value;
    }
}
async function save(publish = published.value) {
    if (!ready.value || busy.value || document.querySelector("dialog[open]")) return;
    error.value = "";
    if (
        !form.value.categoryId ||
        !form.value.content.trim() ||
        !form.value.title.trim() ||
        !form.value.slug.trim()
    ) {
        error.value = "请填写标题、别名、分类和正文";
        return;
    }
    if (
        published.value !== publish &&
        !(await confirmAction(publish ? "确定按当前可见范围发布文章？" : "确定撤回已发布的文章，转为草稿？"))
    )
        return;
    busy.value = true;
    persist();
    try {
        await auth.refresh();
        if (auth.error) throw new Error(auth.error);
        if (!auth.isAdmin || auth.user?.id !== owner) {
            expired();
            return;
        }
        if (id.value) {
            const current = await postApi.getById(id.value);
            if (
                current.updatedAt !== modified.value &&
                !(await confirmAction("服务器版本已变化，仍要用当前内容覆盖吗？"))
            )
                return;
        }
        const data = {
            ...form.value,
            published: publish,
            sourceUrl: form.value.sourceUrl || null,
            coverImage: form.value.coverImage || null,
            description: form.value.description || null,
        };
        const row = id.value ? await postApi.update(id.value, data) : await postApi.create(data);
        clearTimeout(writing);
        keepDraft = false;
        try {
            localStorage.removeItem(draftKey.value);
        } catch {}
        const created = !id.value;
        id.value = row.id;
        fill(row);
        local.value = "";
        saved.value = "已保存 " + formatDate(row.updatedAt);
        announce(publish ? "文章已发布并保存" : "草稿已存档");
        if (created) await router.replace({ name: "Write", params: { id: row.id } });
        revisions.value = await library.history(row.id).catch(() => revisions.value);
    } catch (e) {
        error.value = (e as Error).message;
        persist();
    } finally {
        busy.value = false;
    }
}
async function insert(text: string) {
    if (mode.value === "预览") mode.value = "双栏";
    await nextTick();
    const el = textarea.value;
    if (!el) return;
    el.setRangeText(text, el.selectionStart, el.selectionEnd, "end");
    form.value.content = el.value;
    el.focus();
}
function insertNote(e: Event) {
    const input = e.target as HTMLSelectElement;
    const path = input.value;
    if (!path) return;
    const title = path
        .split("/")
        .pop()!
        .slice(0, -3)
        .replace(/[\[\]]/g, "");
    void insert("[" + title + "](" + router.resolve(noteLink(path)).href + ")");
    input.value = "";
}
async function upload(files?: FileList | null) {
    if (busy.value || !files) return;
    const images = Array.from(files).filter((file) => file.type.startsWith("image/"));
    if (!images.length) return;
    error.value = "";
    busy.value = true;
    try {
        for (const file of images) {
            const image = await mediaApi.upload(file, true);
            await insert("\n![图片](" + image.filePath + ")\n");
        }
    } catch (e) {
        error.value = (e as Error).message;
    } finally {
        busy.value = false;
    }
}
function paste(e: ClipboardEvent) {
    if (!e.clipboardData?.files.length) return;
    e.preventDefault();
    void upload(e.clipboardData.files);
}
async function discard() {
    if (await confirmAction("丢弃本机的未保存修改？")) {
        form.value = JSON.parse(baseline.value);
        persist();
    }
}
function keydown(e: KeyboardEvent) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
        e.preventDefault();
        void save();
    }
    if (e.key === "Escape") focus.value = false;
}
function exit(e: BeforeUnloadEvent) {
    if (dirty.value) {
        persist();
        e.preventDefault();
        e.returnValue = true;
    }
}
async function validateSession() {
    if (document.hidden || !ready.value) return;
    await auth.refresh();
    if (auth.error) {
        error.value = auth.error;
        persist();
        return;
    }
    if (!auth.isAdmin || auth.user?.id !== owner) expired();
}
function expired() {
    persist();
    auth.clear();
    void router.replace({ name: "Login", query: { tab: "posts" } });
}
onBeforeRouteUpdate(async (to) => {
    if (String(to.params.id || "") === id.value) return true;
    if (busy.value || loading.value) return false;
    persist();
    if (dirty.value && !(await confirmAction("还有未保存的修改，确定切换文章？"))) return false;
    ready.value = false;
    id.value = String(to.params.id || "");
    form.value = blank();
    published.value = false;
    selected.value = saved.value = modified.value = local.value = source.value = "";
    void load();
    return true;
});
onBeforeRouteLeave(async (to) => {
    if (busy.value && to.name !== "Login") return false;
    persist();
    return (
        !dirty.value ||
        to.name === "Login" ||
        (await confirmAction("还有未保存的修改。" + local.value + "，确定离开？"))
    );
});
onMounted(() => {
    void load();
    window.addEventListener("focus", validateSession);
    window.addEventListener("keydown", keydown);
    window.addEventListener("pagehide", persist);
    window.addEventListener("beforeunload", exit);
    window.addEventListener("adoru:session-expired", expired);
});
onBeforeUnmount(() => {
    persist();
    clearTimeout(rendering);
    window.removeEventListener("focus", validateSession);
    window.removeEventListener("keydown", keydown);
    window.removeEventListener("pagehide", persist);
    window.removeEventListener("beforeunload", exit);
    window.removeEventListener("adoru:session-expired", expired);
});
</script>
<template>
    <Layout>
        <section class="writer aw-stack" :class="{ focus }">
            <div class="panel aw-panel aw-row tools" data-menu>
                <router-link class="key" to="/admin?tab=posts">返回文章</router-link>
                <button
                    v-for="m in modes"
                    :key="m"
                    class="pixel-btn-small"
                    :aria-pressed="m === mode"
                    @click="mode = m"
                >
                    {{ m }}
                </button>
                <button class="pixel-btn-small" @click="focus = !focus">
                    {{ focus ? "退出专注" : "全屏专注" }}
                </button>
                <span class="grow" role="status">{{
                    busy ? "正在处理…" : dirty ? local || "编辑中" : saved || "文章编辑器"
                }}</span>
                <button class="pixel-btn-small pixel-btn-blue" :disabled="!ready || busy" @click="save()">
                    {{ published ? "保存修改" : "保存草稿" }}
                </button>
                <button
                    class="pixel-btn-small pixel-btn-green"
                    :disabled="!ready || busy"
                    @click="save(!published)"
                >
                    {{ published ? "撤回为草稿" : "发布文章" }}
                </button>
            </div>
            <p v-if="error" role="alert" class="speech aw-alert">
                {{ error }} <button v-if="!ready" @click="load">重试</button>
            </p>
            <p v-if="loading" class="speech">正在读取文章…</p>
            <fieldset v-if="ready" class="sheet" :disabled="busy">
                <div class="panel aw-panel aw-stack manuscript">
                    <input
                        class="pixel-input w-full text-xl"
                        aria-label="文章标题"
                        v-model="form.title"
                        placeholder="文章标题"
                        @input="
                            form.title = ($event.target as HTMLInputElement).value;
                            changeTitle();
                        "
                    />
                    <div class="aw-row" data-menu>
                        <strong>{{ words }} 字 · 约 {{ Math.ceil(words / 300) }} 分钟</strong>
                        <button class="key" @click="insert('## 小标题')">标题</button>
                        <button class="key" @click="insert('**加粗**')">加粗</button>
                        <button class="key" @click="insert('[链接](https://)')">链接</button>
                        <select aria-label="插入笔记" style="max-width: 150px" @change="insertNote">
                            <option value="">插入笔记</option>
                            <option v-for="path in notePaths()" :key="path">{{ path }}</option>
                        </select>
                        <label class="key cursor-pointer"
                            >插图<input
                                type="file"
                                accept="image/*"
                                multiple
                                class="sr-only"
                                @change="upload(($event.target as HTMLInputElement).files)"
                        /></label>
                        <button v-if="dirty" class="key" @click="discard">丢弃修改</button>
                    </div>
                    <div class="panes">
                        <textarea
                            v-show="mode !== '预览'"
                            ref="textarea"
                            class="pixel-input"
                            placeholder="写下你的冒险故事… 支持 Markdown、粘贴或拖入图片"
                            aria-label="文章内容"
                            v-model="form.content"
                            @paste="paste"
                            @dragover.prevent
                            @drop.prevent="upload($event.dataTransfer?.files)"
                        ></textarea>
                        <article
                            v-show="mode !== '编辑'"
                            class="article-content prose"
                            @click="handleContentClick"
                            v-html="preview"
                        ></article>
                    </div>
                    <small
                        >Ctrl / ⌘ + S 保存 · 本机暂存按账户隔离，保留 7 天。共用设备请保存或丢弃后离开。</small
                    >
                </div>
                <aside v-show="!focus" class="panel aw-panel aw-stack">
                    <h2 class="ribbon"><i class="sprite folder"></i>发布设置</h2>
                    <label>别名<input class="pixel-input w-full" v-model="form.slug" /></label>
                    <label
                        >分类<select class="pixel-input w-full" v-model="form.categoryId">
                            <option value="">{{ categories.length ? "请选择" : "请先创建分类" }}</option>
                            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                        </select></label
                    >
                    <div class="aw-row">
                        <label v-for="tag in tags" :key="tag.id" class="badge-choice"
                            ><input
                                class="sr-only"
                                type="checkbox"
                                v-model="form.tagIds"
                                :value="tag.id" /><PixelBadge :name="tag.name" :color="tag.color"
                        /></label>
                    </div>
                    <label
                        >可见范围<select v-model="form.visibility" class="pixel-input w-full">
                            <option value="public">公开</option>
                            <option value="private">仅管理员</option>
                        </select></label
                    >
                    <div class="aw-row">
                        <label><input type="checkbox" v-model="form.featured" /> 精选</label
                        ><label><input type="checkbox" v-model="form.pinned" /> 置顶</label>
                    </div>
                    <label
                        >描述<textarea
                            class="pixel-input w-full"
                            rows="3"
                            v-model="form.description"
                        ></textarea>
                    </label>
                    <label
                        >来源链接<input type="url" v-model="form.sourceUrl" class="pixel-input w-full"
                    /></label>
                    <MediaPicker
                        :model-value="form.coverImage || ''"
                        @update:model-value="form.coverImage = $event"
                    />
                    <label v-if="revisions.length"
                        >版本对比<select class="pixel-input w-full" v-model="selected">
                            <option value="">选择历史版本</option>
                            <option v-for="r in revisions" :key="r.id" :value="r.id">
                                {{ formatDate(r.createdAt) }}
                            </option>
                        </select></label
                    >
                    <div v-if="revision" class="aw-stack">
                        <strong>{{ revision.title }} → {{ form.title }}</strong>
                        <small>自第 {{ changes.line }} 行起 · 红色为旧版，绿色为当前</small>
                        <pre class="old">{{ changes.removed.join("\n") }}</pre>
                        <pre class="new">{{ changes.added.join("\n") }}</pre>
                        <button
                            class="key"
                            @click="
                                form.title = revision.title;
                                form.content = revision.content;
                            "
                        >
                            载入到编辑区
                        </button>
                    </div>
                </aside>
            </fieldset>
        </section>
    </Layout>
</template>
<style scoped>
.writer {
    width: min(96%, 1540px);
    margin: 16px auto;
}
.tools {
    position: sticky;
    top: 60px;
    z-index: 5;
}
.sheet,
.panes {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 290px;
    gap: 12px;
    align-items: start;
    min-width: 0;
}
.panes {
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr));
    align-items: stretch;
}
.panes > * {
    height: 62dvh;
    min-width: 0;
    overflow: auto;
    overflow-wrap: anywhere;
    resize: vertical;
    padding: 12px;
}
.panes textarea {
    font:
        16px/1.75 ui-monospace,
        monospace;
    color: #22334a;
    background: #fffdf2;
}
.panes article {
    background: #fff;
    padding: 16px;
}
aside {
    max-height: 80dvh;
    overflow: auto;
}
aside pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    padding: 5px;
    max-height: 30vh;
    overflow: auto;
}
.old {
    background: #ffe2da;
}
.new {
    background: #dbf8df;
}
.focus {
    position: fixed;
    inset: 0;
    background: #d8ebe4;
    z-index: 45;
    overflow: auto;
    width: 100%;
    margin: 0;
    padding: 10px;
    align-content: start;
}
.focus .sheet {
    grid-template-columns: 1fr;
}
.focus .tools {
    top: 0;
}
.focus .panes > * {
    height: calc(100dvh - 240px);
}
@media (max-width: 900px) {
    .sheet {
        grid-template-columns: minmax(0, 1fr);
    }
    .tools {
        position: static;
    }
    aside {
        max-height: none;
    }
    .panes > * {
        height: 48dvh;
    }
}
</style>
