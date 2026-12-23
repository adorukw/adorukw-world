<script setup lang="ts">
import { API_URL } from "@/shared/config/runtime";
import AdminTable from "@/modules/admin/components/AdminTable.vue";
import { mediaTypes } from "../constants";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { mediaApi } from "../api";
const mediaById = new Map(mediaTypes.map(type => [type.id, type]));
</script>

<template>
    <AdminTable :api="mediaApi" module="medias" label="媒体"
        :headings="['名称', '类型', '大小', '标签']" v-slot="{ item }">
        <td class="p-4 font-medium"><a v-if="item.mediaType==='image'" :href="item.filePath" target="_blank" rel="noopener"><img loading="lazy" width="72" height="54" class="object-cover" :src="API_URL+'/media/'+item.id+'/thumbnail'" :alt="item.altText || item.title"/></a>{{ item.title }}</td>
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
