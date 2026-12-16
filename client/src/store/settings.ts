import { defineStore } from "pinia";
import { onScopeDispose, ref } from "vue";

const key = "adoru-world:background";
export type Background = "classic" | "town";

function parseBackground(value: string | null): Background {
  // 兼容旧版只提供玉虹市时保存的偏好。
  return value === "town" || value === "celadon" ? "town" : "classic";
}

export const useSettingsStore = defineStore("settings", () => {
  const background = ref<Background>("classic");
  const persistent = ref(true);

  try {
    background.value = parseBackground(localStorage.getItem(key));
  } catch {
    persistent.value = false;
  }

  function setBackground(value: Background) {
    background.value = value;
    try {
      localStorage.setItem(key, value);
      persistent.value = true;
    } catch {
      persistent.value = false;
    }
  }

  function syncBackground(event: StorageEvent) {
    if (event.key === key || event.key === null) {
      background.value = parseBackground(event.newValue);
    }
  }
  window.addEventListener("storage", syncBackground);
  onScopeDispose(() => window.removeEventListener("storage", syncBackground));

  return { background, persistent, setBackground };
});
