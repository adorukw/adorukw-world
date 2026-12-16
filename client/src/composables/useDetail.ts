import { ref, shallowRef, watch } from "vue";
import { useRoute } from "vue-router";

// 推荐加载失败不阻断正文，快速切换时忽略上一个页面的响应。
export function useDetail<T>(api: { getBySlug(slug: string): Promise<T>; getRelated(slug: string): Promise<T[]> }) {
    const route = useRoute();
    const record = shallowRef<T | null>(null);
    const related = shallowRef<T[]>([]);
    const loading = ref(false);
    const error = ref("");
    watch(() => route.params.slug, async (slug, _, onCleanup) => {
        if (typeof slug !== "string") return;
        let current = true;
        onCleanup(() => { current = false; });
        record.value = null;
        related.value = [];
        loading.value = true;
        error.value = "";
        try {
            const result = await api.getBySlug(slug);
            if (current) record.value = result;
        } catch (e) {
            if (current) error.value = e instanceof Error ? e.message : "加载失败";
            return;
        } finally {
            if (current) loading.value = false;
        }
        if (!current) return;
        const items = await api.getRelated(slug).catch(() => []);
        if (current) related.value = items;
    }, { immediate: true });
    return { record, related, loading, error };
}
