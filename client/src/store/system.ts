import { defineStore } from "pinia";
import { computed, shallowRef } from "vue";
import { systemApi } from "@/api";

export const useSystemStore = defineStore("system", () => {
  const info = shallowRef<Awaited<ReturnType<typeof systemApi.systemInfo>>>();
  const uploads = computed(() => info.value?.uploads ?? true);
  const launchDate = computed(() => info.value ? Date.parse(info.value.launchDate) : undefined);

  async function load() {
    try {
      info.value = await systemApi.systemInfo();
    } catch {
      info.value = undefined;
    }
  }
  return { info, uploads, launchDate, load };
});
