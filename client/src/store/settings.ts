import { defineStore } from "pinia";
import { onScopeDispose, ref, computed } from "vue";

import { useSystemStore } from "./system";

const key = "adoru-world:background";
export type Background = "classic" | "town";

function parseBackground(value: string | null): Background | null {
  if (!value) return null;
  // 兼容旧版只提供玉虹市时保存的偏好。
  return value === "town" || value === "celadon" ? "town" : "classic";
}

export const useSettingsStore = defineStore("settings", () => {
  const system = useSystemStore();
  const personal = ref<Background | null>(null);
  const background = computed(() => personal.value ?? system.site?.defaultBackground ?? "classic");
  const persistent = ref(true);

  try {
    personal.value = parseBackground(localStorage.getItem(key));
  } catch {
    persistent.value = false;
  }

  function setBackground(value: Background) {
    personal.value = value;
    try {
      localStorage.setItem(key, value);
      persistent.value = true;
    } catch {
      persistent.value = false;
    }
  }

  function syncBackground(event: StorageEvent) {
    if (event.key === key || event.key === null) {
      personal.value = parseBackground(event.newValue);
    }
  }
  window.addEventListener("storage", syncBackground);
  onScopeDispose(() => window.removeEventListener("storage", syncBackground));

  return { background, persistent, setBackground };
});
