import { confirmAction, announce } from "@/shared/utils/feedback";
import { computed, onMounted, ref, shallowRef } from "vue";
import type { Page, PageRequest } from "@/shared/api/http";
import { usePagedList } from "@/shared/composables/usePagedList";
import { PAGE_SIZE } from "@/shared/config/runtime";

export type Row = { id: string; slug?: string; originalName?: string; fileHash?: string; title?: string; name?: string };
export type TableApi<T> = {
  page: (params: PageRequest) => Promise<Page<T>>;
  delete: (id: string) => Promise<void>;
};

export function useAdminTable<T extends Row>(api: TableApi<T>) {
  const list = usePagedList(api.page, PAGE_SIZE.admin);
  const { refresh, error } = list;
  const showModal = ref(false);
  const editingItem = shallowRef<T | null>(null);
  const modalMode = computed(() => editingItem.value ? "update" : "create");

  function openEditModal(row: T | null) {
    editingItem.value = row;
    showModal.value = true;
  }

  async function handleModalSuccess() {
    showModal.value = false;
    await refresh();
  }

  async function handleDelete(row: T) {
    if (!await confirmAction(`确定删除「${row.title ?? row.name}」吗？`)) return;
    try {
      await api.delete(row.id);
      announce("操作已完成");
      await refresh();
    } catch (e) {
      error.value = e instanceof Error ? e.message : "删除失败";
    }
  }

  onMounted(() => refresh());
  return { ...list, showModal, editingItem, modalMode,
    openCreateModal: () => openEditModal(null), openEditModal, handleModalSuccess,
    handleDelete };
}
