<script setup lang="ts" generic="T extends Row">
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

const {
    items, total, error, refresh, loading, hasMore, loadMore, showModal, modalMode, editingItem,
    openCreateModal, openEditModal, handleModalSuccess, handleDelete,
} = useAdminTable(props.api);
</script>

<template>
    <p v-if="error" role="alert" class="speech">
        {{ error }} <button class="pixel-btn-small" @click="refresh()">刷新</button>
    </p>
    <div class="flex justify-between items-center mb-6">
        <span>共 {{ total }} 条记录</span>
        <PixelButton @click="openCreateModal">+ 新增{{ label }}</PixelButton>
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
            <div v-if="!items.length && !loading && !error" class="text-center py-16">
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
            <div v-else-if="loading" role="status" class="text-center py-8">加载中…</div>
            <div v-else-if="items.length" class="flex justify-center mt-10 mb-4">
                <span class="text-gray-600">已加载全部 {{ items.length }} 条</span>
            </div>
        </div>
    </div>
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
