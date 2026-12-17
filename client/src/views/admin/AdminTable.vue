<script setup lang="ts" generic="T extends Row">
import { ref, shallowRef } from "vue";
import { library, type Kind } from "@/api/library";
import ItemTools from "./ItemTools.vue";
import CrudModal from "@/components/common/CrudModal.vue";
import type { forms } from "@/config/forms";
import PixelButton from "@/components/ui/PixelButton.vue";
import { useAdminTable, type Row, type TableApi } from "@/composables/useAdminTable";

const props = defineProps<{
    api: TableApi<T>;
    module: keyof typeof forms;
    label: string;
    headings: string[];
}>();

const kinds: Partial<Record<keyof typeof forms, Kind>> = { posts: "posts", dexs: "dex", medias: "media" };
const kind = kinds[props.module];
const tools = shallowRef<T>();
const trash = ref(false);
const {
    items, total, error, refresh, loading, hasMore, loadMore, showModal, modalMode, editingItem,
    openCreateModal, openEditModal, handleModalSuccess, handleDelete,
} = useAdminTable<T>({
    page: params => props.api.page({ ...params, trash: trash.value || undefined }),
    delete: props.api.delete,
});

function switchList() {
    trash.value = !trash.value;
    items.value = [];
    total.value = 0;
    void refresh();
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
    <div class="flex flex-wrap gap-3 justify-between items-center mb-6">
        <span>共 {{ total }} 条记录</span>
        <button v-if="kind" class="key" :aria-pressed="trash" @click="switchList">{{ trash ? "返回列表" : "回收站" }}</button>
        <PixelButton v-if="!trash" @click="openCreateModal">+ 新增{{ label }}</PixelButton>
    </div>

    <div class="pixel-card">
        <div class="overflow-x-auto">
            <table class="w-full">
                <thead class="bg-gray-100 border-b-4 border-black">
                    <tr>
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
                        <slot :item="item" />
                        <td class="p-4">
                            <button v-if="trash" class="pixel-btn-small pixel-btn-blue" @click="restore(item.id)">恢复</button>
                            <div v-else class="flex gap-2">
                                <button
                                    @click="openEditModal(item)"
                                    class="pixel-btn-small pixel-btn-blue"
                                >
                                    编辑
                                </button>
                                <button v-if="kind" class="pixel-btn-small" @click="tools = item">
                                    {{ kind === "posts" ? "关联与历史" : kind === "dex" ? "日志" : "引用" }}
                                </button>
                                <button
                                    @click="handleDelete(item)"
                                    class="pixel-btn-small pixel-btn-red"
                                >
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

            <div
                v-if="hasMore && items.length > 0"
                class="flex justify-center mt-10 mb-4"
            >
                <button
                    class="pixel-btn"
                    :disabled="loading"
                    @click="loadMore()"
                >
                    <span v-if="loading">加载中…</span>
                    <span v-else>加载更多（已显示 {{ items.length }} 条）</span>
                </button>
            </div>
            <div v-else-if="loading" role="status" class="text-center py-8">加载中…</div>
            <div v-else-if="items.length" class="flex justify-center mt-10 mb-4">
                <span class="text-gray-600">已加载全部 {{ items.length }} 条</span>
            </div>
        </div>
    </div>
    <ItemTools v-if="tools && kind" :kind="kind" :item="tools" @close="tools = undefined" @changed="refresh()" />
    <CrudModal
        v-if="showModal"
        :module="module"
        :label="label"
        :mode="modalMode"
        :initial-data="editingItem"
        @success="handleModalSuccess"
        @close="showModal = false"
    />
</template>
