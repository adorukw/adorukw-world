<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted, nextTick } from "vue";
import { options, question, notice, notificationKind, decide, playTone } from "@/shared/utils/feedback";

const dialog = ref<HTMLDialogElement>();
const words = ref("");
const night = ref(false);
let tick: number, clock: number;
function phase() {
    const h = new Date().getHours();
    night.value = options.night === "night" || (options.night === "auto" && (h >= 19 || h < 6));
    document.documentElement.classList.toggle("night", night.value);
}
watch(
    options,
    () => {
        try {
            localStorage.setItem("adoru:options", JSON.stringify(options));
        } catch {
            /* 本页仍生效 */
        }
        document.documentElement.classList.toggle("still", !options.motion);
        phase();
    },
    { immediate: true },
);
watch(question, async (text) => {
    clearInterval(tick);
    if (!text) {
        dialog.value?.close();
        return;
    }
    words.value = "";
    await nextTick();
    dialog.value?.showModal();
    if (options.motion && options.typewriter && !matchMedia("(prefers-reduced-motion: reduce)").matches)
        tick = window.setInterval(() => {
            words.value = text.slice(0, words.value.length + 1);
            if (words.value === text) clearInterval(tick);
        }, 22);
    else words.value = text;
});
function finish() {
    clearInterval(tick);
    words.value = question.value;
}
function interact(e: Event) {
    if ((e.target as Element).closest("a, button, .badge-choice")) playTone("select");
}
function keys(e: KeyboardEvent) {
    if (
        e.isComposing ||
        e.defaultPrevented ||
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        !(e.target instanceof HTMLElement)
    )
        return;
    const target = e.target;
    if (e.key === "Escape" && !document.querySelector("dialog[open]")) {
        const cancel = document.querySelector<HTMLButtonElement>("[data-dismiss]");
        if (cancel) {
            e.preventDefault();
            cancel.click();
        }
        return;
    }
    if (!e.key.startsWith("Arrow") || target.matches("input,textarea,select,[contenteditable]")) return;
    const menu = target.closest("nav,.switches,.commands,[data-menu]");
    if (!menu) return;
    const entries = Array.from(menu.querySelectorAll<HTMLElement>("button:not(:disabled),a[href]")).filter(
        (el) => el.offsetWidth,
    );
    const i = entries.indexOf(target);
    if (i < 0) return;
    e.preventDefault();
    entries[i + entries.length + (/Up|Left/.test(e.key) ? -1 : 1)]?.focus();
    playTone("select");
}
onMounted(() => {
    clock = window.setInterval(phase, 60000);
    document.addEventListener("click", interact, true);
    document.addEventListener("keydown", keys);
});
onUnmounted(() => {
    clearInterval(tick);
    clearInterval(clock);
    document.removeEventListener("click", interact, true);
    document.removeEventListener("keydown", keys);
});
</script>
<template>
    <dialog ref="dialog" class="panel aw-confirm" aria-label="确认操作" @cancel.prevent="decide(false)">
        <div class="speech" :aria-label="question" @click="finish">{{ words }}</div>
        <div class="aw-row justify-end" data-menu>
            <button class="pixel-btn-small" autofocus @click="decide(false)">取消</button>
            <button class="pixel-btn-small pixel-btn-red" :disabled="words !== question" @click="decide(true)">
                确认
            </button>
        </div>
    </dialog>
    <div v-if="notice" :key="notice" class="speech aw-toast" :data-effect="notificationKind" role="status">
        <i class="sprite ball"></i> {{ notice }}
    </div>
</template>
