<script setup lang="ts">
import { onMounted, ref } from "vue";
import player from "@/assets/firered/player-sprites.png";
import team from "@/assets/firered/overworld.png";
import bag from "@/assets/firered/bag-screens.png";
import tiles from "@/assets/firered/animated-tiles.png";

// 每组四帧，按播放顺序记录图集坐标。
const strips = {
    walk: { src: player, frames: [[25,54], [8,54], [25,54], [42,54]], w: 16, h: 20 },
    turn: { src: team, frames: [[171,104], [204,104], [171,104], [220,104]], w: 16, h: 16 },
    bag: { src: bag, frames: [[272,32], [272,112], [192,32], [192,112]], w: 64, h: 64 },
    flowers: { src: tiles, frames: [[121,219], [138,219], [155,219], [172,219]], w: 64, h: 32 },
} as const;
const props = defineProps<{ name: keyof typeof strips }>();
const strip = strips[props.name];
const canvas = ref<HTMLCanvasElement>();
const ready = ref(false);

onMounted(async () => {
    const image = new Image();
    image.src = strip.src;
    try {
        await image.decode();
    } catch {
        return; // 图集不可用时保留原有静态背景。
    }
    const context = canvas.value?.getContext("2d");
    if (!context) return;

    // 图集用纯色标记透明区。只在加载时取色一次，播放时仅移动画布。
    const { w, h } = strip;
    strip.frames.forEach(([x, y], i) => {
        if (props.name !== "flowers") {
            context.drawImage(image, x, y, w, h, i * w, 0, w, h);
            return;
        }
        // 八丛花合在一块画布中，相邻列错开一帧。
        for (let col = 0; col < 4; col++) {
            const [sx, sy] = strip.frames[(i + col % 2) % 4];
            for (const row of [0, 16]) {
                context.drawImage(image, sx, sy, 16, 16, i * w + col * 16, row, 16, 16);
            }
        }
    });
    const pixels = context.getImageData(0, 0, w * 4, h);
    const data = pixels.data;
    const [r, g, b] = data;
    for (let i = 0; i < data.length; i += 4) {
        if (data[i] === r && data[i+1] === g && data[i+2] === b) data[i+3] = 0;
    }
    context.putImageData(pixels, 0, 0);
    ready.value = true;
});
</script>

<template>
    <span class="sprite-strip" :class="{ ready }" aria-hidden="true">
        <canvas ref="canvas" :width="strip.w * 4" :height="strip.h"></canvas>
    </span>
</template>
