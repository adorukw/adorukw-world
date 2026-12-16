<!-- DropdownMenu.vue -->
<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { moveFocus } from "@/utils/menuKeys";

interface Props {
    options: Array<{ label: string; value: string }>;
    modelValue?: string;
    placeholder?: string;
    disabled?: boolean;
    autoFocus?: boolean;
    width?: string;
}

const props = withDefaults(defineProps<Props>(), {
    placeholder: "请选择...",
    options: () => [],
    modelValue: "",
    disabled: false,
    autoFocus: false,
    width: "w-full",
});

const emit = defineEmits<{
    "update:modelValue": [value: string];
    change: [value: string, option: { label: string; value: string }];
}>();

const isOpen = ref(false);
const dropdownRef = ref<HTMLDivElement | null>(null);
const trigger = ref<HTMLButtonElement>();
const selectedOption = computed(() => props.options.find(option => option.value === props.modelValue));

async function openOptions() {
    if (props.disabled) return;
    isOpen.value = true;
    await nextTick();
    const list = dropdownRef.value?.querySelector(".pixel-dropdown-list");
    const active = list?.querySelector("button.selected") ?? list?.querySelector("button");
    if (active instanceof HTMLElement) active.focus({ preventScroll: true });
    active?.scrollIntoView({ block: "nearest" });
}

function closeOptions() {
    isOpen.value = false;
    trigger.value?.focus({ preventScroll: true });
}

function selectOption(option: Props["options"][number]) {
    closeOptions();
    emit("update:modelValue", option.value);
    emit("change", option.value, option);
}

function handleOutside(event: Event) {
    if (!dropdownRef.value?.contains(event.target as Node)) isOpen.value = false;
}

onMounted(() => {
    if (props.autoFocus) trigger.value?.focus();
    document.addEventListener("click", handleOutside);
    document.addEventListener("focusin", handleOutside);
});
onUnmounted(() => {
    document.removeEventListener("click", handleOutside);
    document.removeEventListener("focusin", handleOutside);
});
</script>

<template>
    <div class="dropdown-container" :class="width">
        <div ref="dropdownRef" class="relative" @keydown.esc="closeOptions">
            <button ref="trigger" type="button" :aria-disabled="disabled" :aria-expanded="isOpen"
                @click="isOpen ? closeOptions() : openOptions()"
                @keydown.down.prevent="openOptions" @keydown.up.prevent="openOptions"
                class="pixel-dropdown w-full px-4 py-3 text-xs md:text-sm text-left flex items-center justify-between">
                <span>{{ selectedOption?.label ?? placeholder }}</span>
                <span class="dropdown-arrow ml-2" aria-hidden="true">{{ isOpen ? "▲" : "▼" }}</span>
            </button>
            <div v-if="isOpen" class="absolute left-0 right-0 mt-1 z-50 pixel-dropdown-list"
                @keydown="moveFocus($event, 'button')">
                <button v-for="option in options" :key="option.value" type="button"
                    class="pixel-dropdown-item w-full text-left" :aria-pressed="option.value === modelValue"
                    :class="{ selected: option.value === modelValue }" @click="selectOption(option)">
                    {{ option.label }}
                </button>
            </div>
        </div>
    </div>
</template>
