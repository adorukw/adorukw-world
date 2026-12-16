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
      clear();
      error.value = "无法验证登录状态，请检查后端连接。";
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
  }

  async function logout() {
    await authApi.logout();
    clear();
  }

  return { user, isAdmin, needsSetup, error, refresh, clear, signIn, logout };
});
