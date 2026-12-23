<script setup lang="ts">
import { ref, reactive, onMounted, watch, computed } from "vue";
import { announce } from "@/shared/utils/feedback";
import { detailFields } from "@/modules/dex/config";
import type { DexCategory } from "@/modules/dex/types";
import type { FormField } from "../types/form";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import MediaPicker from "@/modules/media/components/MediaPicker.vue";
import { forms } from "../config/forms";
import { initialValues, validateForm } from "../utils/form";

import { useSystemStore } from "@/modules/shell/store/system";

const system = useSystemStore();
const props = defineProps<{
    module: keyof typeof forms;
    label: string;
    mode: "create" | "update";
    initialData?: {id:string;details?:Record<string,string|number>} | null;
}>();
const emit = defineEmits(["success", "close"]);
const config = computed(() => forms[props.module][props.mode]);
const loading = ref(false);
const errorMsg = ref("");
const form = reactive<Record<string, string | number | boolean | string[] | Record<string,unknown>>>({});
const extra=ref({...props.initialData?.details});
const fields=computed(()=>props.module==="dexs"?detailFields[form.category as DexCategory]??[]:[]);
const optionsMap = ref<Record<string, {label: string; value: string; color?: string}[]>>({});

watch(() => props.initialData, row => {
    for (const key of Object.keys(form)) delete form[key];
    Object.assign(form, initialValues(config.value.fields, row ?? {}));
}, { immediate: true });

onMounted(async () => {
    try {
        await Promise.all(config.value.fields.map(async field => {
            if (field.optionsGetter) optionsMap.value[field.key] = await field.optionsGetter();
        }));
    } catch (error) {
        errorMsg.value = error instanceof Error ? error.message : "选项加载失败";
    }
});

async function handleSubmit() {
    if (loading.value || Object.values(uploadingFiles).some(Boolean)) return;
    errorMsg.value = validateForm(config.value.fields, form);
    if (errorMsg.value) return;
    loading.value = true;
    const data: Record<string,unknown> = { ...form };
    if(props.module==="dexs") data.details=Object.fromEntries(fields.value
        .map(field=>[field.key,extra.value[field.key]])
        .filter(([,value])=>value!=null && value!==""));
    for (const field of config.value.fields) {
        if (!field.required && data[field.key] === "") data[field.key] = null;
    }
    try {
        const save=config.value.saveApi as (values:Record<string,unknown>,id?:string)=>Promise<unknown>;
        await save(data, props.initialData?.id);
        if(props.module==="dexs")announce(props.mode==="create"?"新作品已收录到图鉴！":"图鉴已更新","dex");
        else announce("已保存"+props.label);
        emit("success");
    } catch (err) {
        errorMsg.value = err instanceof Error ? err.message : "操作失败";
    } finally {
        loading.value = false;
    }
}

const uploadingFiles = reactive<Record<string, boolean>>({});

async function handleFileUpload(field: FormField, event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files?.length) return;

    const file = input.files[0];
    if (!field.uploadApi) {
        errorMsg.value = "无法上传文件";
        return;
    }

    uploadingFiles[field.key] = true;
    errorMsg.value = "";

    try {
        const { filePath, fileSize, mimeType, mediaType, metadata, originalName, reused } = await field.uploadApi(file);
        if (reused) throw new Error("此文件已在媒体库中，可直接选择或编辑已有记录");
        Object.assign(form, {
            [field.key]: filePath, filePath, fileSize, mimeType, mediaType, originalName, metaData: metadata,
        });
    } catch (err) {
        form[field.key] = "";
        errorMsg.value = err instanceof Error ? err.message : "文件上传失败";
    } finally {
        uploadingFiles[field.key] = false;
    }
}
</script>

<template>
    <div
        class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
    >
        <div
            class="bg-white border-4 border-black w-full max-w-3xl max-h-[90vh] overflow-y-auto pixel-card"
        >
            <!-- Header -->
            <div class="p-6 border-b-4 border-black">
                <h2 class="pixel-text text-xl">
                    {{ mode === "create" ? "新建" : "编辑" }} {{ label }}
                </h2>
            </div>

            <!-- Body -->
            <form @submit.prevent="handleSubmit" class="p-6 space-y-6">
                <div v-for="field in config.fields" :key="field.key">
                    <label class="block mb-2 pixel-text text-sm">
                        {{ field.label }}
                        <span v-if="field.required" class="text-red-500"
                            >*</span
                        >
                    </label>

                    <!-- Text / Number -->
                    <input
                        v-if="['text', 'number', 'date'].includes(field.type)"
                        v-model="form[field.key]"
                        class="w-full p-3 border-4 border-black focus:outline-none focus:ring-2 focus:ring-sky"
                        :type="field.type"
                        :min="field.key === 'progressTotal' ? 1 : ['progress','rating'].includes(field.key) ? 0 : undefined"
                        :max="field.key === 'rating' ? 10 : undefined"
                        :step="field.key === 'rating' ? 0.1 : undefined"
                        :placeholder="field.placeholder"
                    />

                    <!-- Textarea -->
                    <textarea
                        v-else-if="field.type === 'textarea'"
                        :value="String(form[field.key]??'')" @input="form[field.key]=($event.target as HTMLTextAreaElement).value"
                        class="w-full p-3 border-4 border-black focus:outline-none focus:ring-2 focus:ring-sky"
                        :rows="field.rows || 4"
                        :placeholder="field.placeholder"
                    ></textarea>

                    <!-- Select -->
                    <select
                        v-else-if="field.type === 'select'"
                        v-model="form[field.key]"
                        class="w-full p-3 border-4 border-black bg-white"
                    >
                        <option disabled value="">
                            {{ field.key === "categoryId" && !optionsMap.categoryId?.length ? "请先在文章分类中创建分类" : "请选择" + field.label }}
                        </option>
                        <option
                            v-for="opt in optionsMap[field.key]"
                            :key="opt.value"
                            :value="opt.value"
                        >
                            {{ opt.label }}
                        </option>
                    </select>

                    <!-- Multi Select -->
                    <div
                        v-else-if="field.type === 'multiSelect'"
                        class="flex flex-wrap gap-2"
                    >
                        <label
                            v-for="opt in optionsMap[field.key]"
                            :key="opt.value"
                            class="badge-choice"
                        >
                            <input
                                type="checkbox"
                                :value="opt.value"
                                v-model="form[field.key]"
                                class="sr-only"
                            />
                            <PixelBadge :name="opt.label" :color="opt.color" />
                        </label>
                    </div>

                    <!-- Switch -->
                    <label
                        v-else-if="field.type === 'switch'"
                        class="inline-flex items-center cursor-pointer"
                    >
                        <input
                            type="checkbox"
                            v-model="form[field.key]"
                            class="badge-switch" :aria-label="field.label"
                        />
                        <PixelBadge class="ml-2" kind="status" :status="form[field.key] ? 'published' : 'draft'"
                            :name="form[field.key] ? '开启' : '关闭'" />
                    </label>

                    <div v-else-if="field.type === 'file'" class="space-y-2">
                        <p v-if="!system.uploads">当前站点已关闭文件上传</p>
                        <input
                            type="file"
                            :accept="field.accept"
                            @change="(e) => handleFileUpload(field, e)"
                            class="w-full p-3 border-4 border-black focus:outline-none focus:ring-2 focus:ring-sky"
                            :disabled="!system.uploads || uploadingFiles[field.key]"
                        />

                        <!-- 上传进度/状态 -->
                        <div
                            v-if="uploadingFiles[field.key]"
                            class="text-sm text-blue-600"
                        >
                            上传中…
                        </div>

                        <!-- 显示已上传的文件 -->
                        <div
                            v-if="form[field.key]"
                            class="text-sm text-green-600"
                        >
                            已上传 {{ form[field.key] }}
                        </div>
                    </div>
                    <!-- Media Picker -->
                    <div
                        v-else-if="field.type === 'mediaPicker'"
                        class="space-y-2"
                    >
                        <MediaPicker :model-value="String(form[field.key]??'')" @update:model-value="form[field.key]=$event" />
                    </div>
                </div>

                <label v-for="field in fields" :key="field.key" class="aw-stack">{{field.label}}
                    <input :type="field.type" :min="field.min" :max="field.max" :step="field.step" v-model="extra[field.key]"/>
                </label>
                <div v-if="errorMsg" class="text-red-500 pixel-text text-sm">
                    {{ errorMsg }}
                </div>

                <!-- Footer -->
                <div
                    class="flex justify-end gap-4 pt-4 border-t-4 border-black"
                >
                    <button
                        type="button"
                        data-dismiss :disabled="loading" @click="emit('close')"
                        class="pixel-btn"
                    >
                        取消
                    </button>
                    <button
                        type="submit"
                        :disabled="loading || Object.values(uploadingFiles).some(Boolean)"
                        class="pixel-btn pixel-btn-blue"
                    >
                        {{ loading ? "保存中..." : "保存" }}
                    </button>
                </div>
            </form>
        </div>
    </div>
</template>
