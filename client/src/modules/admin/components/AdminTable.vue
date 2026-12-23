<script setup lang="ts" generic="T extends Row">
import { useRouter, useRoute } from "vue-router";
import { request } from "@/shared/api/resource";
import { mediaTagApi } from "@/modules/media/api";
import { confirmAction, announce } from "@/shared/utils/feedback";
import { watch, onUnmounted, ref, shallowRef } from "vue";
import { library, type Kind } from "@/modules/library/api";
import ItemTools from "./ItemTools.vue";
import CrudModal from "./CrudModal.vue";
import type { forms } from "../config/forms";
import PixelButton from "@/shared/components/ui/PixelButton.vue";
import { useAdminTable, type Row, type TableApi } from "../composables/useAdminTable";

const props = defineProps<{
    api: TableApi<T>;
    module: keyof typeof forms | "posts";
    label: string;
    headings: string[];
}>();

const kinds: Partial<Record<keyof typeof forms | "posts", Kind>> = {
    posts: "posts",
    dexs: "dex",
    medias: "media",
};
const kind = kinds[props.module];
const tools = shallowRef<T>();
const router = useRouter();
const centralized = useRoute().query.tab === "trash";
const trash = ref(centralized),
    q = ref(""),
    sort = ref(""),
    filter = ref(""),
    asc = ref(false);
const selected = ref<string[]>([]),
    busy = ref(false),
    tag = ref("");
const tags = ref<{ id: string; name: string }[]>([]);
const choices =
    kind === "posts"
        ? { draft: "草稿", public: "已公开", featured: "推荐" }
        : kind === "dex"
          ? { planned: "计划中", in_progress: "进行中", completed: "完成", paused: "暂停", dropped: "放弃" }
          : { image: "图片", audio: "音频", book: "书籍", video: "视频" };
const sorts =
    kind === "posts"
        ? { createdAt: "创建时间", views: "阅读量", readingTime: "阅读时长" }
        : kind === "dex"
          ? { createdAt: "创建时间", rating: "评分", year: "年份" }
          : { uploadedAt: "上传时间", fileSize: "文件大小" };

async function page(params: Parameters<TableApi<T>["page"]>[0]) {
    const keyword = q.value.trim();
    if (!kind) {
        const result = await props.api.page(params);
        const rows = result.items.filter((row) =>
            [row.name, row.slug].some((v) => v?.toLowerCase().includes(keyword.toLowerCase())),
        );
        if (sort.value)
            rows.sort((a, b) => (asc.value ? 1 : -1) * (a.name ?? "").localeCompare(b.name ?? "", "zh"));
        return {
            ...result,
            total: rows.length,
            items: rows.slice(params.skip, (params.skip ?? 0) + (params.limit ?? rows.length)),
        };
    }
    const value = filter.value;
    const condition =
        kind === "posts"
            ? {
                  published: value === "draft" ? false : value === "public" ? true : undefined,
                  featured: value === "featured" || undefined,
              }
            : kind === "dex"
              ? { status: value }
              : { media_type: value };
    const query = {
        ...params,
        ...condition,
        q: keyword,
        sort: sort.value,
        order: asc.value ? ("asc" as const) : ("desc" as const),
        trash: trash.value || undefined,
    };
    return props.api.page(query);
}
const {
    items,
    total,
    error,
    refresh,
    loading,
    hasMore,
    loadMore,
    showModal,
    modalMode,
    editingItem,
    openCreateModal,
    openEditModal,
    handleModalSuccess,
    handleDelete,
} = useAdminTable<T>({
    page,
    delete: props.api.delete,
});

if (kind === "media")
    mediaTagApi
        .list()
        .then((rows) => (tags.value = rows))
        .catch(() => (error.value = "媒体标签加载失败"));
let timer: number;
watch([q, sort, filter, asc, trash], () => {
    clearTimeout(timer);
    selected.value = [];
    items.value = [];
    total.value = 0;
    timer = window.setTimeout(() => refresh(), 250);
});
onUnmounted(() => clearTimeout(timer));
watch(items, (rows) => {
    selected.value = selected.value.filter((id) => rows.some((row) => row.id === id));
});
function edit(row?: T) {
    if (kind === "posts") void router.push({ name: "Write", params: { id: row?.id } });
    else if (row) openEditModal(row);
    else openCreateModal();
}
async function batch(action: string, patch?: Record<string, unknown>) {
    const restoring = trash.value;
    const ids = selected.value.slice();
    if (
        !kind ||
        busy.value ||
        !ids.length ||
        !(await confirmAction("将对 " + ids.length + " 项执行「" + action + "」，继续吗？"))
    )
        return;
    busy.value = true;
    const failures: string[] = [];
    for (const id of ids) {
        try {
            if (restoring) await library.restore(kind, id);
            else if (patch)
                await request("/" + kind + "/" + encodeURIComponent(id), {
                    method: "PUT",
                    body: JSON.stringify(patch),
                });
            else await props.api.delete(id);
        } catch (e) {
            failures.push(e instanceof Error ? e.message : "操作失败");
        }
    }
    selected.value = [];
    await refresh();
    busy.value = false;
    if (failures.length) error.value = failures.length + " 项未完成 · " + failures[0];
    announce(
        "已完成 " + (ids.length - failures.length) + " / " + ids.length + " 项",
        failures.length ? "error" : "save",
    );
}

async function restore(id: string) {
    if (!kind) return;
    try {
        await library.restore(kind, id);
        await refresh();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "恢复失败";
    }
}
</script>

<template>
    <p v-if="error" role="alert" class="speech">
        {{ error }} <button class="pixel-btn-small" @click="refresh()">刷新</button>
    </p>
    <fieldset class="panel aw-panel aw-row mb-6 min-w-0" :disabled="busy">
        <input type="search" v-model="q" maxlength="100" placeholder="搜索列表" aria-label="搜索列表" />
        <select v-if="kind" v-model="filter" aria-label="筛选">
            <option value="">全部</option>
            <option
                v-for="(name, key) in choices"
                :key="key"
                :value="key"
                :disabled="trash && key === 'public'"
            >
                {{ name }}
            </option>
        </select>
        <select v-model="sort" aria-label="排序">
            <option value="">默认排序</option>
            <option value="title">名称</option>
            <optgroup v-if="kind" label="属性">
                <option v-for="(name, key) in sorts" :key="key" :value="key">{{ name }}</option>
            </optgroup></select
        ><button class="key" @click="asc = !asc">{{ asc ? "升序" : "降序" }}</button>
        <span>共 {{ total }} 条记录</span>
        <button
            v-if="kind && !centralized"
            class="key"
            :aria-pressed="trash"
            @click="
                filter = '';
                trash = !trash;
            "
        >
            {{ trash ? "返回列表" : "回收站" }}
        </button>
        <PixelButton v-if="!trash" @click="edit()">+ 新增{{ label }}</PixelButton>
    </fieldset>

    <fieldset v-if="selected.length" class="panel aw-row aw-panel mb-4 min-w-0" :disabled="busy">
        <b>已选 {{ selected.length }}</b>
        <button v-if="trash" class="key" @click="batch('恢复')">批量恢复</button>
        <template v-else>
            <template v-if="kind === 'media'"
                ><select v-model="tag" aria-label="目标标签">
                    <option value="">选择标签</option>
                    <option v-for="t in tags" :key="t.id" :value="t.id">{{ t.name }}</option>
                </select>
                <button class="key" :disabled="!tag" @click="batch('替换原有全部标签', { tagIds: [tag] })">
                    替换标签
                </button></template
            >
            <template v-else>
                <button
                    v-for="flag in [true, false]"
                    :key="String(flag)"
                    class="key"
                    @click="
                        batch(
                            (flag ? '设为' : '取消') + (kind === 'posts' ? '推荐' : '最爱'),
                            kind === 'posts' ? { featured: flag } : { favorite: flag },
                        )
                    "
                >
                    {{ flag ? "设为" : "取消" }}{{ kind === "posts" ? "推荐" : "最爱" }}
                </button>
            </template>
            <button class="pixel-btn-small pixel-btn-red" @click="batch('移入回收站')">移入回收站</button>
        </template>
    </fieldset>
    <fieldset class="pixel-card min-w-0" :disabled="busy">
        <div class="overflow-x-auto">
            <table class="w-full">
                <thead class="bg-gray-100 border-b-4 border-black">
                    <tr>
                        <th v-if="kind">
                            <input
                                type="checkbox"
                                aria-label="全选已加载"
                                :disabled="busy"
                                :checked="!!items.length && selected.length === items.length"
                                @change="
                                    selected = selected.length === items.length ? [] : items.map((r) => r.id)
                                "
                            />
                        </th>
                        <th v-for="heading in headings" :key="heading" class="p-4 text-left pixel-text">
                            {{ heading }}
                        </th>
                        <th class="p-4 text-left pixel-text">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr
                        v-for="item in items"
                        :key="item.id"
                        class="border-b-2 border-gray-200 hover:bg-gray-50 transition-colors"
                    >
                        <td v-if="kind">
                            <input
                                type="checkbox"
                                v-model="selected"
                                :value="item.id"
                                :aria-label="'选择' + item.title"
                                :disabled="busy"
                            />
                        </td>
                        <slot :item="item" />
                        <td class="p-4">
                            <button
                                v-if="trash"
                                class="pixel-btn-small pixel-btn-blue"
                                @click="restore(item.id)"
                            >
                                恢复
                            </button>
                            <div v-else class="flex gap-2">
                                <button @click="edit(item)" class="pixel-btn-small pixel-btn-blue">编辑</button>
                                <button v-if="kind" class="pixel-btn-small" @click="tools = item">
                                    {{ kind === "posts" ? "关联与历史" : kind === "dex" ? "日志" : "引用" }}
                                </button>
                                <button @click="handleDelete(item)" class="pixel-btn-small pixel-btn-red">
                                    {{ kind ? "移入回收站" : "删除" }}
                                </button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
            <div v-if="!items.length && !loading && !error" class="text-center py-16">
                <i class="sprite mail mb-4" style="--size: 48px"></i>
                <h3 class="pixel-text text-lg mb-2">暂无数据</h3>
                <p v-if="!trash" class="text-gray-600 mb-6">点击上方按钮添加新内容</p>
            </div>

            <div v-if="hasMore && items.length > 0" class="flex justify-center mt-10 mb-4">
                <button class="pixel-btn" :disabled="loading" @click="loadMore()">
                    <span v-if="loading">加载中…</span>
                    <span v-else>加载更多（已显示 {{ items.length }} 条）</span>
                </button>
            </div>
            <div v-else-if="loading" role="status" class="text-center py-8">加载中…</div>
            <div v-else-if="items.length" class="flex justify-center mt-10 mb-4">
                <span class="text-gray-600">已加载全部 {{ items.length }} 条</span>
            </div>
        </div>
    </fieldset>
    <ItemTools
        v-if="tools && kind"
        :kind="kind"
        :item="tools"
        @close="tools = undefined"
        @changed="refresh()"
    />
    <CrudModal
        v-if="showModal && module !== 'posts'"
        :module="module"
        :label="label"
        :mode="modalMode"
        :initial-data="editingItem"
        @success="handleModalSuccess"
        @close="showModal = false"
    />
</template>
