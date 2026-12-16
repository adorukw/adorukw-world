<script setup lang="ts">
import AdminTable from "./AdminTable.vue";
import { dexCategories, dexStatuses } from "@/constants";
import PixelBadge from "@/components/ui/PixelBadge.vue";
import { dexApi } from "@/api";
</script>

<template>
    <AdminTable :api="dexApi" module="dexs" label="图鉴"
        :headings="['标题', '类别', '状态', '题材']" v-slot="{ item }">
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
    </AdminTable>
</template>
