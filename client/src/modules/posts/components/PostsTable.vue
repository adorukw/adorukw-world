<script setup lang="ts">
import { formatDate } from "@/shared/utils/feedback";
import AdminTable from "@/modules/admin/components/AdminTable.vue";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { postApi } from "../api";
</script>

<template>
    <AdminTable :api="postApi" module="posts" label="文章"
        :headings="['标题', '分类', '标签', '创建时间', '状态']" v-slot="{ item }">
        <td class="p-4 font-medium truncate max-w-xs">
            {{ item.pinned ? "★ " : "" }}{{ item.title }}
        </td>
        <td class="p-4">
            <PixelBadge kind="category" :name="item.category?.name ?? '未分类'" :color="item.category?.color" />
        </td>
        <td class="p-4">
            <div class="tags">
                <PixelBadge v-for="tag in item.tags" :key="tag.id"
                    :name="tag.name" :color="tag.color" />
            </div>
        </td>
        <td class="p-4">{{ formatDate(item.createdAt) }}</td>
        <td class="p-4">
            <PixelBadge kind="status" :status="item.published ? 'published' : 'draft'"
                :name="item.visibility === 'private' ? '私密' : item.published ? '已发布' : '未发布'" />
        </td>
    </AdminTable>
</template>
