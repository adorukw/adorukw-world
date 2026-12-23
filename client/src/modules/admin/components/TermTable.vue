<script setup lang="ts">
import { postCategoryApi, postTagApi } from "@/modules/posts/api";
import { dexGenreApi } from "@/modules/dex/api";
import { mediaTagApi } from "@/modules/media/api";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import type { TableApi } from "../composables/useAdminTable";
import type { PostTagResponse, PostCategoryResponse } from "@/modules/posts/types";
import AdminTable from "./AdminTable.vue";

const resources = {
    postCategories: { api: postCategoryApi, label: "分类", headings: ["名称", "别名", "侧栏显示", "文章数"] },
    postTags: { api: postTagApi, label: "文章标签", headings: ["名称", "别名", "颜色", "使用次数"] },
    mediaTags: { api: mediaTagApi, label: "媒体标签", headings: ["名称", "颜色"] },
    dexGenres: { api: dexGenreApi, label: "题材", headings: ["名称", "颜色"] },
};
const props = defineProps<{ module: keyof typeof resources }>();
const { api, label, headings } = resources[props.module];
type Term = Omit<PostTagResponse, "count"> & Partial<Pick<PostCategoryResponse, "icon" | "count" | "visible" | "sortOrder">>;
const tableApi: TableApi<Term> = api;
const category = props.module === "postCategories";
const showCount = category || props.module === "postTags";
</script>

<template>
    <AdminTable :api="tableApi" :module="module" :label="label" :headings="headings" v-slot="{ item }">
        <td class="p-4">
            <PixelBadge :kind="category ? 'category' : 'label'" :name="item.name" :color="item.color" />
        </td>
        <td v-if="showCount" class="p-4 text-gray-600">{{ item.slug }}</td>
        <td v-if="category" class="p-4">{{ item.icon }} {{ item.visible ? "显示 · 排序 " + item.sortOrder : "隐藏" }}</td>
        <td v-else class="p-4">
            <div class="flex items-center gap-2">
                <span class="w-5 h-5 border-2 border-black" :style="{ backgroundColor: item.color }"></span>
                <span class="font-mono">{{ item.color }}</span>
            </div>
        </td>
        <td v-if="showCount" class="p-4">
            <span class="tag-count">{{ item.count }} {{ category ? '篇' : '次' }}</span>
        </td>
    </AdminTable>
</template>
