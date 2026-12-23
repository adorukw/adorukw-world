<script setup lang="ts">
import { ref } from "vue";
import { mediaApi } from "../api";
import type { MediaResponse } from "../types";

import { usePagedList } from "@/shared/composables/usePagedList";
import { API_URL, PAGE_SIZE } from "@/shared/config/runtime";
import { useSystemStore } from "@/modules/shell/store/system";

const system = useSystemStore();
const props = defineProps<{
    modelValue?: string;
}>();

const emit = defineEmits<{
    "update:modelValue": [value: string];
}>();

const { items: mediaList, loading, hasMore, loadMore, refresh, error } = usePagedList(
    params => mediaApi.page({ ...params, media_type: "image" }), PAGE_SIZE.catalog,
);
const showPicker = ref(false);
const selectedPath = ref("");
const uploading = ref(false);

function openPicker() {
    selectedPath.value = props.modelValue || "";
    refresh();
    showPicker.value = true;
}

function selectMedia(media: MediaResponse) {
    selectedPath.value =
        selectedPath.value === media.filePath ? "" : media.filePath;
}

function confirm() {
    emit("update:modelValue", selectedPath.value);
    showPicker.value = false;
}

async function handleUpload(event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files?.length) return;

    uploading.value = true;
    try {
        const res = await mediaApi.upload(input.files[0], true);
        selectedPath.value = res.filePath;
        confirm();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "上传失败";
    } finally {
        uploading.value = false;
        input.value = ""; // 清空 input 以便重复上传
    }
}
</script>

<template>
    <!-- 封面预览 + 选择按钮 -->
    <div class="space-y-2">
        <div
            v-if="modelValue"
            class="relative w-48 h-32 border-4 border-black overflow-hidden"
        >
            <img
                :src="modelValue"
                class="w-full h-full object-cover"
                alt="封面预览"
            />
            <button
                type="button"
                @click="emit('update:modelValue', '')"
                class="absolute top-1 right-1 pixel-btn-small pixel-btn-red"
            >
                移除
            </button>
        </div>
        <button
            type="button"
            @click="openPicker"
            class="pixel-btn pixel-btn-blue gap-1"
        >
            <i class="sprite folder" aria-hidden="true"></i>{{ modelValue ? "更换封面" : "选择封面" }}
        </button>
    </div>

    <input class="pixel-input w-full mt-2" placeholder="也可粘贴图片地址" aria-label="封面地址"
        :value="modelValue" @change="emit('update:modelValue', ($event.target as HTMLInputElement).value.trim())" />

    <!-- 媒体选择器弹窗 -->
    <Teleport to="body">
        <div
            v-if="showPicker"
            class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
            @click.self="!uploading && (showPicker = false)"
        >
            <div
                class="bg-white border-4 border-black w-full max-w-4xl max-h-[85vh] flex flex-col pixel-card"
            >
                <p v-if="error" role="alert">{{ error }}</p>
                <div
                    class="p-4 border-b-4 border-black flex flex-wrap gap-2 items-center justify-between"
                >
                    <h2 class="pixel-text text-lg">选择封面图片</h2>
                    <div class="flex items-center gap-3">
                        <!-- 上传新图片 -->
                        <label v-if="system.uploads"
                            class="pixel-btn pixel-btn-green text-sm cursor-pointer"
                        >
                            上传新图片
                            <input
                                type="file"
                                accept=".jpg,.jpeg,.png,.gif,.webp"
                                class="hidden"
                                @change="handleUpload"
                                :disabled="uploading"
                            />
                        </label>
                        <span v-if="uploading" class="text-sm text-blue-600"
                            >上传中…</span
                        >
                    </div>
                </div>

                <!-- 图片网格 -->
                <div class="flex-1 overflow-y-auto p-4">
                    <div
                        v-if="!loading && !error && !mediaList.length"
                        class="text-center py-10 text-gray-400 pixel-text"
                    >
                        媒体库中还没有图片
                    </div>
                    <div
                        class="grid grid-cols-4 md:grid-cols-5 lg:grid-cols-6 gap-3"
                    >
                        <div
                            v-for="media in mediaList"
                            :key="media.id"
                            @click="selectMedia(media)"
                            class="relative border-4 cursor-pointer overflow-hidden aspect-square transition-all"
                            :class="
                                selectedPath === media.filePath
                                    ? 'border-sky ring-4 ring-sky/50 scale-105'
                                    : 'border-black hover:border-gray-400'
                            "
                        >
                            <img
                                :src="API_URL+'/media/'+media.id+'/thumbnail'" loading="lazy"
                                class="w-full h-full object-cover"
                                :alt="media.altText || media.title"
                            />
                            <!-- 预览文件名 -->
                            <div
                                class="absolute bottom-0 left-0 right-0 bg-black/60 text-white text-xs px-1 py-0.5 truncate"
                            >
                                {{ media.title }}
                            </div>
                        </div>
                    </div>
                    <p v-if="loading" role="status">加载中…</p>
                    <button v-else-if="hasMore" type="button" class="pixel-btn mt-4" @click="loadMore">
                        加载更多
                    </button>
                </div>

                <!-- 底部 -->
                <div class="p-4 border-t-4 border-black flex justify-end gap-3">
                    <button
                        type="button"
                        data-dismiss :disabled="uploading" @click="showPicker = false"
                        class="pixel-btn"
                    >
                        取消
                    </button>
                    <button
                        type="button"
                        :disabled="uploading" @click="confirm"
                        class="pixel-btn pixel-btn-blue"
                    >
                        确认选择
                    </button>
                </div>
            </div>
        </div>
    </Teleport>
</template>
