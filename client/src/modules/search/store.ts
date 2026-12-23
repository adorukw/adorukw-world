import { PAGE_SIZE } from "@/shared/config/runtime";
import { defineStore } from "pinia";
import { ref } from "vue";
import { searchApi as api } from "@/shared/api/search";
import type { SearchResultItem } from "@/shared/types/search";

export const useSearchStore = defineStore("search", () => {
  const items = ref<SearchResultItem[]>([]);
  const total = ref(0);
  const query = ref("");
  const entityType = ref<SearchResultItem["type"]>();
  const loading = ref(false);
  const error = ref<string | null>(null);
  const skip = ref(0);
  const limit = ref(PAGE_SIZE.search);

  let controller:AbortController|undefined;
  let requestId = 0;

  const search = async (q: string, type?: SearchResultItem["type"], reset = true) => {
    controller?.abort(); controller=new AbortController();
    const id = ++requestId;

    loading.value = !!q;
    error.value = null;
    query.value = q;
    entityType.value = type;

    if (reset) {
      skip.value = 0;
      total.value = 0;
      items.value = [];
    }

    if (!q) return;
    try {
      const res = await api.search(q, type, skip.value, limit.value,controller.signal);
      if (id !== requestId) return;
      if (reset) items.value = res.items;
      else {
        items.value.push(...res.items);
      }
      total.value = res.total;
      return res;
    } catch (err) {
      if (id !== requestId) return;
      if (!reset) skip.value -= limit.value;
      error.value = err instanceof Error ? err.message : "搜索失败";
    } finally {
      if (id === requestId) loading.value = false;
    }
  };

  const loadMore = async () => {
    if (loading.value || items.value.length >= total.value) return;
    skip.value += limit.value;
    await search(query.value, entityType.value, false);
  };

  return {
    items,
    total,
    query,
    entityType,
    loading,
    error,
    skip,
    search,
    loadMore,
  };
});
