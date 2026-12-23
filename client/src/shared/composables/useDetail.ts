import { ApiError } from "@/shared/api/http";
import { ref, shallowRef, watch } from "vue";
import { useRoute } from "vue-router";

// 推荐加载失败不阻断正文，快速切换时忽略上一个页面的响应。
export function useDetail<T>(api: { getBySlug(slug: string,signal?:AbortSignal): Promise<T>; getRelated(slug: string,signal?:AbortSignal): Promise<T[]> }) {
    const route = useRoute();
    const record = shallowRef<T | null>(null);
    const related = shallowRef<T[]>([]);
    const loading = ref(false);
    const error = ref("");
    const retry = ref(0);
    const missing = ref(false);
    watch([() => route.params.slug,retry], async ([slug], _, onCleanup) => {
        missing.value=false;
        const controller = new AbortController();
        if (typeof slug !== "string") return;
        let current = true;
        onCleanup(() => { current = false;controller.abort(); });
        record.value = null;
        related.value = [];
        loading.value = true;
        error.value = "";
        try {
            const result = await api.getBySlug(slug,controller.signal);
            if (current) record.value = result;
        } catch (e) {
            if (current) { missing.value=e instanceof ApiError && e.status===404; error.value = e instanceof Error ? e.message : "加载失败"; }
            return;
        } finally {
            if (current) loading.value = false;
        }
        if (!current) return;
        const items = await api.getRelated(slug,controller.signal).catch(() => []);
        if (current) related.value = items;
    }, { immediate: true });
    return { record, related, loading, error, missing, reload:()=>retry.value++ };
}
