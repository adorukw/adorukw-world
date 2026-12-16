<script setup lang="ts">
import AdminTable from "./AdminTable.vue";
import { mediaTypes } from "@/constants";
import PixelBadge from "@/components/ui/PixelBadge.vue";
import { mediaApi } from "@/api";
const mediaById = new Map(mediaTypes.map(type => [type.id, type]));
</script>

<template>
    <AdminTable :api="mediaApi" module="medias" label="媒体"
        :headings="['名称', '类型', '大小', '标签']" v-slot="{ item }">
        <td class="p-4 font-medium">{{ item.title }}</td>
        <td class="p-4">
            <PixelBadge kind="category" :name="mediaById.get(item.mediaType)?.name ?? item.mediaType"
                :color="mediaById.get(item.mediaType)?.color" />
        </td>
        <td class="p-4">{{ item.fileSize }}</td>
        <td class="p-4">
            <div class="tags">
                <PixelBadge v-for="tag in item.tags" :key="tag.id"
                    :name="tag.name" :color="tag.color" />
            </div>
        </td>
    </AdminTable>
</template>
