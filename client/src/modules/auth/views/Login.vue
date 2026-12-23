<script setup lang="ts">
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import Layout from "@/modules/shell/components/Layout.vue";
import { useAuthStore } from "../store";
import { passwordHint, validateNewPassword } from "../utils/password";

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();
const username = ref("");
const password = ref("");
const confirmation = ref("");
const code = ref("");
const error = ref("");
const busy = ref(false);

async function submit() {
    if (busy.value) return;
    if (auth.needsSetup) {
        error.value = validateNewPassword(password.value, confirmation.value);
        if (error.value) return;
    }
    busy.value = true;
    error.value = "";
    try {
        if (auth.user) {
            await auth.logout();
            username.value = "";
        } else {
            await auth.signIn(username.value, password.value, code.value);
            if (auth.isAdmin) await router.replace({ name: "Admin", query: { tab: route.query.tab } });
        }
    } catch (e) {
        error.value = e instanceof Error ? e.message : "登录失败，请重试";
        await auth.refresh();
    } finally {
        password.value = confirmation.value = code.value = "";
        busy.value = false;
    }
}
</script>

<template>
    <Layout>
        <section class="wrap login-page">
            <header class="route-title">
                <h1><i class="sprite" data-route="/admin"></i>{{ auth.needsSetup ? "创建首位管理员" : "管理入口" }}</h1>
                <p>深灰市</p>
            </header>
            <div class="speech" role="status">
                <span v-if="auth.error">{{ auth.error }}</span>
                <span v-else-if="auth.needsSetup">首次使用，请输入服务器上的一次性初始化码，并为管理员设置密码。</span>
                <span v-else-if="auth.user">已登录为 {{ auth.user.username }}。此账户没有管理权限，请切换管理员账户。</span>
                <span v-else>请使用管理员账户登录，继续管理站点。</span>
            </div>
            <form class="panel account-form" @submit.prevent="submit">
                <button v-if="auth.error" type="button" class="pixel-btn" @click="router.go(0)">重新连接</button>
                <template v-else>
                    <template v-if="!auth.user">
                        <label v-if="auth.needsSetup">初始化码
                            <input type="password" required maxlength="128" autocomplete="off" v-model.trim="code" />
                        </label>
                        <label>用户名
                            <input name="username" autocomplete="username" required pattern="[A-Za-z0-9_.\-]{3,32}"
                                title="3 至 32 位字母、数字、点、下划线或短横线" v-model.trim="username" />
                        </label>
                        <label>密码
                            <input type="password" name="password" :autocomplete="auth.needsSetup ? 'new-password' : 'current-password'"
                                required v-model="password" />
                        </label>
                        <label v-if="auth.needsSetup">确认密码
                            <input type="password" autocomplete="new-password" required v-model="confirmation" />
                        </label>
                        <small v-if="auth.needsSetup">用户名使用 3 至 32 位英文字母、数字、点、下划线或短横线。{{ passwordHint }}</small>
                    </template>
                    <p v-if="error" role="alert">{{ error }}</p>
                    <div class="flex flex-wrap gap-3 justify-end">
                        <router-link class="pixel-btn" to="/">返回首页</router-link>
                        <button type="submit" class="pixel-btn pixel-btn-blue" :disabled="busy">
                            {{ busy ? "请稍候…" : auth.user ? "切换账户" : auth.needsSetup ? "创建并登录" : "登录" }}
                        </button>
                    </div>
                </template>
            </form>
        </section>
    </Layout>
</template>

<style scoped>
.login-page { max-width: 520px; display: grid; gap: 16px; padding-block: 24px; }
.login-page .speech { font-size: 18px }
</style>
