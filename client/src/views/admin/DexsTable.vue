<script setup lang="ts">
import { ref, onMounted } from "vue";
import { dexCategories, dexStatuses } from "@/constants";
import { useDexStore } from "@/store";
import CrudModal from "@/components/common/CrudModal.vue";
import PixelBadge from "@/components/ui/PixelBadge.vue";
import PixelButton from "@/components/ui/PixelButton.vue";
import type { DexResponse } from "@/types";
import { useInfiniteList } from "@/composables";

const dexStore = useDexStore();
const {
    items: items,
    loading,
    hasMore,
    loadMore,
    refresh,
} = useInfiniteList({
    fetchFn: (params: { skip?: number; limit?: number }) =>
        dexStore.getDexs(params),
    pageSize: 5,
});

const showModal = ref(false);
const modalMode = ref<"create" | "update">("create");
const editingItem = ref<DexResponse | null>(null);

onMounted(async () => {
    await refresh();
});

async function openCreateModal() {
    modalMode.value = "create";
    editingItem.value = null;
    showModal.value = true;
}

async function openEditModal(item: any) {
    modalMode.value = "update";
    editingItem.value = {
        ...item,
        categoryId: item.category?.id,
        tagIds: item.tags?.map((t: any) => t.id) || [],
    };
    showModal.value = true;
}

async function handleModalSuccess() {
    showModal.value = false;
    await dexStore.getDexs();
    items.value = dexStore.dexs;
}

async function handleDelete(item: any) {
    if (!confirm(`确定删除 "${item.title}" 吗？`)) return;
    try {
        await dexStore.deleteDex(item.id);
        await dexStore.getDexs();
        items.value = dexStore.dexs;
    } catch (e) {
        alert("删除失败");
    }
}
</script>

<template>
    <div class="flex justify-between items-center mb-6">
        <span class="">共 {{ items?.length }} 条记录</span>
        <PixelButton @click="openCreateModal">+ 新增图鉴</PixelButton>
    </div>

    <div class="pixel-card">
        <div class="overflow-x-auto">
            <table class="w-full">
                <thead class="bg-gray-100 border-b-4 border-black">
                    <tr>
                        <th class="p-4 text-left pixel-text">标题</th>
                        <th class="p-4 text-left pixel-text">类别</th>
                        <th class="p-4 text-left pixel-text">状态</th>
                        <th class="p-4 text-left pixel-text">题材</th>
                        <th class="p-4 text-left pixel-text text-sm">操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr
                        v-for="item in items"
                        :key="item.id"
                        class="border-b-2 border-gray-200 hover:bg-gray-50"
                    >
                        <td class="p-4 font-medium">{{ item.title }}</td>
                        <td class="p-4">
                            <PixelBadge kind="category" :data-category="item.category"
                                :name="dexCategories.find(c => c.id === item.category)?.name ?? item.category" />
                        </td>
                        <td class="p-4">
                            <PixelBadge kind="status" :status="item.status"
                                :name="dexStatuses.find(s => s.id === item.status)?.name ?? item.status" />
                        </td>
                        <td class="p-4">
                            <div class="tags">
                                <PixelBadge v-for="genre in item.genres" :key="genre.id"
                                    :name="genre.name" :color="genre.color" />
                            </div>
                        </td>
                        <td class="p-4">
                            <div class="flex gap-2">
                                <button
                                    @click="openEditModal(item)"
                                    class="pixel-btn-small pixel-btn-blue"
                                >
                                    编辑
                                </button>
                                <button
                                    @click="handleDelete(item)"
                                    class="pixel-btn-small pixel-btn-red"
                                >
                                    删除
                                </button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
            <div v-if="items?.length === 0" class="text-center py-16">
                <i class="sprite mail mb-4" style="--size: 48px"></i>
                <h3 class="pixel-text text-lg mb-2">暂无数据</h3>
                <p class="text-gray-600 mb-6">点击上方按钮添加新内容</p>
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
            <div v-else class="flex justify-center mt-10 mb-4">
                <span class="text-gray-600">已加载全部 {{ items.length }} 条</span>
            </div>
        </div>
    </div>
    <CrudModal
        v-if="showModal"
        module="dexs"
        :mode="modalMode"
        :initial-data="editingItem"
        @success="handleModalSuccess"
        @close="showModal = false"
    />
</template>
