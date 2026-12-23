<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { moveFocus } from "@/shared/utils/menuKeys";
import Knowledge from "../components/Knowledge.vue";
import Layout from "@/modules/shell/components/Layout.vue";
import SearchInput from "../components/SearchInput.vue";
import SearchResultCard from "../components/SearchResultCard.vue";
import { useAuthStore } from "@/modules/auth/store";
import { useSearchStore } from "../store";
import type { SearchResultItem } from "@/shared/types/search";

const route = useRoute();
const router = useRouter();
const store = useSearchStore();

const keyword = ref("");
type Filter = SearchResultItem["type"] | "note" | undefined;
const selectedType = ref<Filter>();
const applied = computed(() => (typeof route.query.q === "string" ? route.query.q.trim() : ""));
function search(q: string, type: Filter) {
    return type === "note" ? store.search("") : store.search(q, type);
}

const auth = useAuthStore();
const typeOptions = computed(() =>
    (
        [
            { value: undefined, label: "全部" },
            { value: "post", label: "文章" },
            { value: "note", label: "笔记" },
            { value: "dex", label: "图鉴" },
            { value: "media", label: "媒体" },
        ] as const
    ).filter((item) => auth.isAdmin || item.value !== "media"),
);

function doSearch() {
    const q = keyword.value.trim() || undefined;
    const type = selectedType.value;
    if (route.query.q === q && route.query.type === type) {
        search(q ?? "", type);
    } else {
        router.replace({ query: { q, type } });
    }
}

// 顶部搜索、结果页筛选和浏览器前进后退都以当前地址为准。
watch(
    () => route.query,
    ({ q, type }) => {
        if (route.name !== "Search") return;
        keyword.value = typeof q === "string" ? q.trim() : "";
        selectedType.value = typeOptions.value.find((option) => option.value === type)?.value;
        search(keyword.value, selectedType.value);
    },
    { immediate: true },
);

const getRouterLink = (item: SearchResultItem) => {
    const { type, slug } = item;
    if (type === "post") return `/post/${slug}`;
    if (type === "dex") return `/dex/${slug}`;
    return "/admin?tab=medias";
};

const switchType = (type: Filter) => {
    selectedType.value = type;
    doSearch();
};
</script>

<template>
    <Layout>
        <!-- 搜索头部 -->
        <section class="wrap pixel-box">
            <div class="max-w-3xl mx-auto px-4 text-center relative z-10">
                <h1 class="pixel-text text-2xl mb-4">全局搜索</h1>
                <p class="text-gray-600 mb-6">
                    {{ auth.isAdmin ? "搜索文章、笔记、图鉴和媒体" : "搜索文章、笔记和图鉴" }}
                </p>

                <!-- 搜索输入框 -->
                <SearchInput
                    v-model="keyword"
                    placeholder="输入关键词搜索…"
                    button-text="搜索"
                    @search="doSearch"
                    @clear="doSearch"
                />
            </div>
        </section>

        <!-- 筛选栏 -->
        <section class="py-4">
            <div class="max-w-3xl mx-auto px-4">
                <div @keydown="moveFocus($event, 'button')" class="switches justify-center panel">
                    <button
                        v-for="opt in typeOptions"
                        :key="opt.value || 'all'"
                        @click="switchType(opt.value)"
                        :aria-pressed="selectedType === opt.value"
                    >
                        {{ opt.label }}
                    </button>
                </div>
            </div>
        </section>

        <!-- 结果区 -->
        <section class="py-8">
            <div class="max-w-3xl mx-auto px-4">
                <Knowledge
                    v-if="applied && selectedType !== 'media'"
                    :key="JSON.stringify([selectedType, applied])"
                    :keyword="applied"
                    :notes="!selectedType || selectedType === 'note'"
                    :items="store.items"
                />
                <template v-if="selectedType !== 'note' || !applied">
                    <div v-if="store.loading" class="map-caption text-center py-16">
                        <i class="sprite star mb-4" style="--size: 48px"></i>
                        <p>搜索中……</p>
                    </div>

                    <div v-else-if="store.error" class="speech" role="alert">
                        {{ store.error }} <button class="pixel-btn-small" @click="doSearch">重试</button>
                    </div>

                    <!-- 结果数量 -->
                    <div v-else-if="store.items.length > 0" class="map-caption mb-6 text-sm text-gray-500">
                        共找到
                        <strong class="text-black">{{ store.total }}</strong> 条结果
                        <span v-if="store.query">（关键词：{{ store.query }}）</span>
                    </div>

                    <!-- 结果列表 -->
                    <div v-if="store.items.length > 0" class="space-y-4">
                        <router-link
                            class="block"
                            v-for="item in store.items"
                            :key="item.id"
                            :to="getRouterLink(item)"
                        >
                            <SearchResultCard :key="item.id" :item="item" />
                        </router-link>

                        <!-- 加载更多 -->
                        <div v-if="store.items.length < store.total" class="text-center">
                            <button @click="store.loadMore()" :disabled="store.loading" class="pixel-btn">
                                {{ store.loading ? "加载中…" : "加载更多" }}
                            </button>
                        </div>
                    </div>

                    <!-- 无结果 -->
                    <div
                        v-else-if="!store.loading && !store.error && store.query"
                        class="map-caption text-center py-16"
                    >
                        <i class="sprite search mb-4" style="--size: 48px"></i>
                        <h2 class="text-lg font-bold mb-2">文章、图鉴或媒体暂无匹配</h2>
                        <p class="text-gray-500 mb-6">试试其他关键词吧</p>
                    </div>

                    <!-- 初次进入未搜索 -->
                    <div v-else-if="!store.query" class="map-caption text-center py-16 text-gray-600">
                        <i class="sprite leaf mb-4" style="--size: 48px"></i>
                        <p>输入关键词开始搜索</p>
                    </div>
                </template>
            </div>
        </section>
    </Layout>
</template>
