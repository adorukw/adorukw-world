import { computed, ref, shallowRef } from "vue";
import { defineStore } from "pinia";
import { authApi, type User } from "@/api/auth";

export const useAuthStore = defineStore("auth", () => {
  const user = shallowRef<User | null>(null);
  const isAdmin = computed(() => user.value?.role === "admin" && user.value.active);
  const needsSetup = ref(false);
  const error = ref("");
  let revision = 0;

  function clear() {
    ++revision;
    user.value = null;
    needsSetup.value = false;
    error.value = "";
  }

  async function refresh() {
    const ticket = ++revision;
    try {
      const session = await authApi.session();
      if (ticket !== revision) return;
      user.value = session.user;
      needsSetup.value = session.needsSetup;
      error.value = "";
    } catch {
      if (ticket !== revision) return;
      error.value = "暂时无法验证会话，已保留编辑内容。请检查连接。";
    }
  }

  async function signIn(username: string, password: string, code: string) {
    const credentials = { username, password };
    const account = needsSetup.value
      ? await authApi.setup({ ...credentials, code })
      : await authApi.login(credentials);
    ++revision;
    user.value = account;
    needsSetup.value = false;
    error.value = "";
  }

  async function logout() {
    await authApi.logout();
    clear();
  }

  return { user, isAdmin, needsSetup, error, refresh, clear, signIn, logout };
});
