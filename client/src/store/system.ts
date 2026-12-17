import { defineStore } from "pinia";
import { computed, shallowRef } from "vue";
import { systemApi } from "@/api";
import { library, type Site } from "@/api/library";

export const useSystemStore = defineStore("system", () => {
  const info = shallowRef<Awaited<ReturnType<typeof systemApi.systemInfo>>>();
  const site = shallowRef<Site>();
  const name = computed(() => site.value?.siteName || "AdoruWorld");
  const uploads = computed(() => info.value?.uploads ?? true);
  const launchDate = computed(() => {
    const date = site.value?.siteStartedAt || info.value?.launchDate;
    return date ? Date.parse(date) : undefined;
  });

  async function load() {
    const [runtime, settings] = await Promise.allSettled([systemApi.systemInfo(), library.site()]);
    if (runtime.status === "fulfilled") info.value = runtime.value;
    if (settings.status === "fulfilled") site.value = settings.value;
  }
  async function saveSite(data: Site) {
    site.value = await library.saveSite(data);
  }
  return { info, site, name, uploads, launchDate, load, saveSite };
});
