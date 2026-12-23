<script setup lang="ts">
import AdminTable from "@/modules/admin/components/AdminTable.vue";
import { dexCategories, dexStatusName } from "../constants";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { dexApi } from "../api";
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
                :name="dexStatusName(item.status, item.category)" />
        </td>
        <td class="p-4">
            <div class="tags">
                <PixelBadge v-for="genre in item.genres" :key="genre.id"
                    :name="genre.name" :color="genre.color" />
            </div>
        </td>
    </AdminTable>
</template>
