<!-- SearchInput.vue -->
<script setup lang="ts">
import { ref, watch, onMounted } from "vue";

interface Props {
    placeholder?: string;
    modelValue?: string;
    buttonText?: string;
    buttonIcon?: string;
    disabled?: boolean;
    autoFocus?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
    placeholder: "搜索...",
    buttonText: "搜索",
    buttonIcon: "🔍",
    modelValue: "",
    disabled: false,
    autoFocus: false,
});

const emit = defineEmits<{
    "update:modelValue": [value: string];
    search: [value: string];
    clear: [];
}>();

const searchQuery = ref(props.modelValue);
const inputRef = ref<HTMLInputElement | null>(null);

// 监听外部 modelValue 变化
watch(
    () => props.modelValue,
    (newValue) => {
        searchQuery.value = newValue;
    },
);

// 同步到外部
const updateValue = (value: string) => {
    searchQuery.value = value;
    emit("update:modelValue", value);
};

// 搜索按钮点击
const handleSearch = () => {
    emit("search", searchQuery.value);
};

// 清空搜索
const clearSearch = () => {
    updateValue("");
    emit("clear");
    inputRef.value?.focus();
};

// 回车键触发搜索
const handleKeydown = (event: KeyboardEvent) => {
    if (event.key === "Enter") {
        handleSearch();
    }
};

// 自动聚焦
onMounted(() => {
    if (props.autoFocus && inputRef.value) {
        inputRef.value.focus();
    }
});
</script>

<template>
    <div class="search-container">
        <div class="query">
            <input ref="inputRef" :value="searchQuery" :aria-label="placeholder" :placeholder="placeholder"
                :disabled="disabled" class="pixel-input"
                @input="updateValue(($event.target as HTMLInputElement).value)" @keydown="handleKeydown">
            <button v-if="searchQuery" class="clear" @click="clearSearch" :disabled="disabled" aria-label="清空">×</button>
            <button class="pixel-btn" :disabled="disabled" @click="handleSearch" :aria-label="buttonText || '搜索'">
                <i v-if="buttonIcon" class="sprite search"></i>{{ buttonText }}
            </button>
        </div>
        <slot name="hint" /><slot name="history" />
    </div>
</template>
