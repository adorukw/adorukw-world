import { computed, ref, shallowRef } from "vue";
import type { Page, PageRequest } from "@/shared/api/http";

export function usePagedList<T>(fetchPage: (params: PageRequest) => Promise<Page<T>>, limit: number) {
  const items = shallowRef<T[]>([]);
  const total = ref(0);
  const loading = ref(false);
  const error = ref("");
  const hasMore = computed(() => items.value.length < total.value);
  let generation = 0;

  async function refresh(append = false) {
    const id = ++generation;
    loading.value = true;
    error.value = "";
    try {
      const skip = append ? items.value.length : 0;
      const page = await fetchPage({ skip, limit });
      if (generation !== id) return;
      total.value = page.total;
      items.value = append ? [...items.value, ...page.items] : page.items;
    } catch (e) {
      if (generation === id) error.value = e instanceof Error ? e.message : "列表加载失败";
    } finally {
      if (generation === id) loading.value = false;
    }
  }

  return { items, total, loading, error, hasMore, refresh, loadMore: () => refresh(true) };
}
