<template>
    <button :type="type" :disabled="disabled || loading" :aria-busy="loading" :class="[
        'pixel-btn',
        colorClass,
        sizeClass,
        disabled ? 'cursor-not-allowed opacity-70' : '',
        block ? 'w-full' : '',
        customClass
    ]" @click="$emit('click', $event)" @mouseenter="$emit('mouseenter', $event)"
        @mouseleave="$emit('mouseleave', $event)">
        <!-- 按钮内容插槽 -->
        <slot>
            {{ text }}
        </slot>

        <!-- 加载状态 -->
        <span v-if="loading" class="ml-2">
            <svg class="animate-spin h-4 w-4 inline" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z">
                </path>
            </svg>
        </span>
    </button>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
    // 颜色类型
    color?: 'red' | 'blue' | 'green' | 'yellow' | 'custom'
    // 按钮类型
    type?: 'button' | 'submit' | 'reset'
    // 尺寸
    size?: 'sm' | 'md' | 'lg'
    // 是否禁用
    disabled?: boolean
    // 是否显示为块级元素
    block?: boolean
    // 加载状态
    loading?: boolean
    // 按钮文本
    text?: string
    // 自定义类名
    customClass?: string
    // 自定义背景色
    customColor?: string
    // 自定义阴影颜色
    customShadow?: {
        insetTopLeft?: string
        insetBottomRight?: string
        outer?: string
    }
}

const props = withDefaults(defineProps<Props>(), {
    color: 'yellow',
    type: 'button',
    size: 'md',
    disabled: false,
    block: false,
    loading: false,
    text: '',
    customClass: '',
    customColor: '',
})

// 定义事件
defineEmits<{
    click: [event: MouseEvent]
    mouseenter: [event: MouseEvent]
    mouseleave: [event: MouseEvent]
}>()

// 计算颜色类
const colorClass = computed(() => {
    if (props.color === 'custom') return 'pixel-btn-custom'
    return `pixel-btn-${props.color}`
})

const sizeClass = computed(() => 'pixel-btn-' + props.size);
</script>
