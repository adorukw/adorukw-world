<script setup lang="ts">
import { confirmAction } from "@/shared/utils/feedback";
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { authApi, userApi, type User, type Role } from "../api";
import { useAuthStore } from "../store";
import { passwordHint, validateNewPassword } from "../utils/password";
import { usePagedList } from "@/shared/composables/usePagedList";
import { PAGE_SIZE } from "@/shared/config/runtime";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";

const auth = useAuthStore();
const router = useRouter();
const { items, loading, total, hasMore, loadMore, refresh, error } = usePagedList(userApi.page, PAGE_SIZE.admin);
const editing = ref<User | null>(null);
const mode = ref<"new" | "edit" | "password" | "profile" | null>(null);
const nickname = ref("");
const avatar = ref("");
const bio = ref("");
const username = ref("");
const password = ref("");
const currentPassword = ref("");
const confirmPassword = ref("");
const role = ref<Role>("user");
const active = ref(true);
const saving = ref(false);
const message = ref("");

onMounted(() => refresh());

function open(account: User | null, profile = false) {
    editing.value = account;
    nickname.value = account?.nickname ?? "";
    avatar.value = account?.avatar ?? "";
    bio.value = account?.bio ?? "";
    mode.value = profile ? "profile" : !account ? "new" : account.id === auth.user?.id ? "password" : "edit";
    username.value = account?.username ?? "";
    role.value = account?.role ?? "user";
    active.value = account?.active ?? true;
    password.value = currentPassword.value = confirmPassword.value = "";
    error.value = message.value = "";
}

function close() {
    mode.value = null;
    password.value = currentPassword.value = confirmPassword.value = "";
    error.value = "";
}

async function submit() {
    if (saving.value) return;
    if (mode.value !== "profile" && (mode.value !== "edit" || password.value)) {
        error.value = validateNewPassword(password.value, confirmPassword.value);
        if (error.value) return;
    }
    saving.value = true;
    error.value = "";
    try {
        if (mode.value === "password") {
            await authApi.changePassword(currentPassword.value, password.value);
            auth.clear();
            await router.replace({ name: "Login", query: { tab: "users" } });
            return;
        }
        if (mode.value === "profile" && editing.value) {
            const data = { nickname: nickname.value || null, avatar: avatar.value || null, bio: bio.value || null };
            if (editing.value.id === auth.user?.id) {
                await authApi.profile(data);
                await auth.refresh();
            } else {
                await userApi.update(editing.value.id, data);
            }
            message.value = "资料已更新";
        } else if (editing.value) {
            await userApi.update(editing.value.id, {
                active: active.value, role: role.value, password: password.value || undefined,
            });
            message.value = "已保存账户，原登录会话已失效。";
        } else {
            await userApi.create({ username: username.value, role: role.value, password: password.value });
            message.value = "已创建账户 " + username.value;
        }
        close();
        await refresh();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "保存失败";
    } finally {
        saving.value = false;
    }
}

async function remove(account: User) {
    if (!await confirmAction("确定删除账户「" + account.username + "」并注销其全部会话吗？")) return;
    saving.value = true;
    message.value = "";
    try {
        await userApi.delete(account.id);
        await refresh();
    } catch (e) {
        error.value = e instanceof Error ? e.message : "删除失败";
    } finally {
        saving.value = false;
    }
}
</script>

<template>
    <form v-if="mode" class="panel account-form max-w-xl mx-auto" @submit.prevent="submit">
        <h2 class="ribbon"><i class="sprite ball"></i>
            {{ mode === "profile" ? "用户资料" : mode === "new" ? "新增用户" : mode === "password" ? "修改我的密码" : "编辑用户" }}
        </h2>
        <label>用户名
            <input v-model.trim="username" required :disabled="mode !== 'new'" autocomplete="off"
                pattern="[A-Za-z0-9_.\-]{3,32}" title="3 至 32 位字母、数字、点、下划线或短横线" />
        </label>
        <template v-if="mode === 'profile'">
            <label>昵称<input v-model.trim="nickname" maxlength="64"></label>
            <label>头像地址<input type="url" v-model.trim="avatar" placeholder="https://"></label>
            <label>简介<textarea class="pixel-input" v-model.trim="bio" maxlength="500"></textarea></label>
            <small>创建时间　{{ editing?.createdAt ?? "未知" }}</small>
            <small>更新时间　{{ editing?.updatedAt ?? "未知" }}</small>
            <small>最近登录　{{ editing?.lastLoginAt ?? "暂无记录" }}</small>
        </template>
        <template v-else>
            <template v-if="mode !== 'password'">
                <label>角色
                    <select v-model="role">
                        <option value="user">普通用户</option>
                        <option value="admin">管理员</option>
                    </select>
                </label>
                <label v-if="mode === 'edit'">状态
                    <select v-model="active">
                        <option :value="true">启用</option>
                        <option :value="false">停用</option>
                    </select>
                </label>
            </template>
            <label v-else>原密码
                <input type="password" v-model="currentPassword" required autocomplete="current-password" />
            </label>
            <label>{{ mode === "edit" ? "重置密码（留空保留原密码）" : "新密码" }}
                <input type="password" v-model="password" :required="mode !== 'edit'" autocomplete="new-password" />
            </label>
            <small>{{ passwordHint }}</small>
            <label v-if="mode !== 'edit' || password">确认密码
                <input type="password" v-model="confirmPassword" required autocomplete="new-password" />
            </label>
            <small v-if="mode !== 'new'">保存后，该账户需要重新登录。</small>
        </template>
        <p v-if="error" role="alert">{{ error }}</p>
        <div class="flex gap-3 justify-end">
            <button type="button" class="pixel-btn" @click="close" :disabled="saving">取消</button>
            <button class="pixel-btn pixel-btn-blue" :disabled="saving">保存</button>
        </div>
    </form>
    <template v-else>
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6">
            <span>共 {{ total }} 个账户</span>
            <button class="pixel-btn pixel-btn-blue" @click="open(null)" :disabled="saving">+ 新增用户</button>
        </div>
        <p v-if="error" class="speech" role="alert">{{ error }} <button @click="refresh()">刷新</button></p>
        <p v-else-if="message" class="speech" role="status">{{ message }}</p>
        <div class="pixel-card">
            <div class="overflow-x-auto">
                <table class="w-full text-left">
                    <thead class="bg-gray-100 border-b-4 border-black">
                        <tr><th v-for="heading in ['用户名', '角色', '状态', '操作']" :key="heading" class="p-4">{{ heading }}</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="account in items" :key="account.id" class="border-b-2 border-gray-200">
                            <td class="p-4">
                                <img v-if="account.avatar" :src="account.avatar" width="32" height="32" alt="">
                                {{ account.username }} {{ account.nickname }}
                            </td>
                            <td class="p-4"><PixelBadge kind="category" :name="account.role === 'admin' ? '管理员' : '普通用户'"
                                :color="account.role === 'admin' ? '#BD3939' : '#1863C6'" /></td>
                            <td class="p-4"><PixelBadge kind="status" :name="account.active ? '启用' : '停用'"
                                :status="account.active ? 'published' : 'draft'" /></td>
                            <td class="p-4">
                                <div class="flex gap-2">
                                    <button class="pixel-btn-small pixel-btn-blue" @click="open(account)" :disabled="saving">
                                        {{ account.id === auth.user?.id ? "修改密码" : "编辑" }}
                                    </button>
                                    <button class="pixel-btn-small" @click="open(account, true)">资料</button>
                                    <button v-if="account.id !== auth.user?.id" class="pixel-btn-small pixel-btn-red"
                                        :disabled="saving" @click="remove(account)">删除</button>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <div class="text-center my-4">
                <span v-if="loading">加载中…</span>
                <button v-else-if="hasMore" class="pixel-btn" @click="loadMore">加载更多</button>
            </div>
        </div>
    </template>
</template>
