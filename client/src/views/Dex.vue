<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import Layout from "@/components/layout/Layout.vue";
import SearchInput from "@/components/ui/SearchInput.vue";
import DropdownMenu from "@/components/ui/DropdownMenu.vue";
import DexCard from "@/components/ui/DexCard.vue";
import { dexCategories, dexStatuses } from "@/constants";
import type { DexCategory, DexStatus, DexStats } from "@/types";
import { useDexStore } from "@/store";
import { useInfiniteList } from "@/composables";

const dexStore = useDexStore();

const dexStats = ref<DexStats>({
    total: 0,
    byCategory: {},
    byStatus: {},
    averageRating: 0,
});

const {
    items: dexs,
    loading,
    hasMore,
    loadMore,
    refresh,
} = useInfiniteList({
    fetchFn: (params: {
        category?: string;
        status?: string;
        skip?: number;
        limit?: number;
    }) => dexStore.getDexs(params),
    pageSize: 12,
});

onMounted(async () => {
    await refresh();
    await dexStore.getDexStats();
    dexStats.value = dexStore.dexStats;
});

const selectedCategory = ref<DexCategory | "all">("all");
const selectedStatus = ref<DexStatus | "all">("all");
const searchQuery = ref("");
const viewMode = ref<"grid" | "list">("grid");

watch([selectedCategory, selectedStatus], async () => {
    refresh({
        category:
            selectedCategory.value === "all"
                ? undefined
                : selectedCategory.value,
        status:
            selectedStatus.value === "all" ? undefined : selectedStatus.value,
    });
});

const statusOptions = computed(() => {
    const options = [{ label: "全部状态", value: "all" }];
    dexStatuses.forEach((s) => {
        options.push({
            label: s.name,
            value: s.id,
        });
    });
    return options;
});

const router = useRouter();
function searchDex(value: string) {
    const q = value.trim();
    if (q) router.push({ path: "/search", query: { q, type: "dex" } });
}

const categoryIcons = {
    anime: "star", movie: "film", tv: "screen", game: "game",
    book: "book", music: "music", other: "folder",
};
</script>

<template>
    <Layout>
        <header class="wrap route-title">
            <h1><i class="sprite" data-route="/dex"></i>收藏图鉴</h1>
            <p>记录读过的书、玩过的游戏与看过的故事</p>
        </header>

        <section class="py-4">
            <div class="max-w-6xl mx-auto px-4 relative z-10">
                <div class="grid grid-cols-4 md:grid-cols-7 gap-3">
                    <button v-for="cat in dexCategories" :key="cat.id"
                        class="dex-type" :aria-pressed="selectedCategory === cat.id"
                        @click="
                            selectedCategory =
                                selectedCategory === cat.id ? 'all' : cat.id
                        "
                    >
                        <i class="sprite" :class="categoryIcons[cat.id]"></i>
                        <div class="text-xs">
                            {{ cat.name }}
                        </div>
                        <div class="text-xs mt-1">
                            {{ dexStats.byCategory[cat.slug] || 0 }}
                        </div>
                    </button>
                </div>
            </div>
        </section>

        <section class="py-8">
            <div class="max-w-6xl mx-auto px-4">
                <div
                    class="flex flex-wrap items-center justify-between gap-4 mb-6"
                >
                    <div class="dex-tools">
                        <SearchInput
                            v-model="searchQuery"
                            placeholder="搜索图鉴..."
                            @search="searchDex"
                        />
                        <DropdownMenu
                            v-model="selectedStatus"
                            :options="statusOptions"
                            placeholder="全部状态"
                            class="text-sm py-2"
                            width="w-48"
                        ></DropdownMenu>
                    </div>

                    <div class="flex items-center gap-2">
                        <button
                            class="key" aria-label="网格视图"
                            :aria-pressed="viewMode === 'grid'"
                            @click="viewMode = 'grid'"
                        >
                            <svg
                                class="w-5 h-5"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                            >
                                <path
                                    stroke-linecap="round"
                                    stroke-linejoin="round"
                                    stroke-width="2"
                                    d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"
                                />
                            </svg>
                        </button>
                        <button
                            class="key" aria-label="列表视图"
                            :aria-pressed="viewMode === 'list'"
                            @click="viewMode = 'list'"
                        >
                            <svg
                                class="w-5 h-5"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                            >
                                <path
                                    stroke-linecap="round"
                                    stroke-linejoin="round"
                                    stroke-width="2"
                                    d="M4 6h16M4 10h16M4 14h16M4 18h16"
                                />
                            </svg>
                        </button>
                    </div>
                </div>

                <div class="flex flex-wrap items-center gap-4 mb-6 pixel-box">
                    <div class="flex items-center gap-2">
                        <span class="pixel-text text-xs">总计:</span>
                        <span class="pixel-text text-lg text-sky-dark">{{
                            dexStats.total
                        }}</span>
                    </div>
                    <div class="w-px h-6"></div>
                    <div class="flex items-center gap-2">
                        <span class="pixel-text text-xs">平均评分:</span>
                        <span class="pixel-text text-lg text-gold-dark">{{
                            dexStats.averageRating
                        }}</span>
                    </div>
                    <div class="w-px h-6"></div>
                    <div class="flex items-center gap-2">
                        <span class="pixel-text text-xs">已完成:</span>
                        <span class="pixel-text text-lg text-grass-dark">{{
                            dexStats.byStatus.completed
                        }}</span>
                    </div>
                </div>

                <!-- Grid 视图 -->
                <div
                    v-if="viewMode === 'grid'"
                    class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-4 gap-4"
                >
                    <DexCard
                        v-for="(entry, index) in dexs"
                        :key="entry.id"
                        :entry="entry"
                        :index="index"
                        :view-mode="'grid'"
                    />
                </div>

                <!-- List 视图 -->
                <div v-else class="space-y-3">
                    <DexCard
                        v-for="(entry, index) in dexs"
                        :key="entry.id"
                        :entry="entry"
                        :index="index"
                        :view-mode="'list'"
                    />
                </div>

                <div
                    v-if="hasMore && dexs.length > 0"
                    class="flex justify-center mt-10 mb-4"
                >
                    <button
                        class="pixel-btn"
                        :disabled="loading"
                        @click="loadMore()"
                    >
                        <span v-if="loading">加载中…</span>
                        <span v-else>加载更多（已显示
                                {{ dexs.length }} 条）</span>
                    </button>
                </div>
                <div v-else class="flex justify-center mt-10 mb-4">
                    <span class="text-gray-600">已加载全部 {{ dexs.length }} 条</span>
                </div>

                <div v-if="dexs.length === 0" class="text-center py-16">
                    <i class="sprite search mb-4" style="--size: 48px"></i>
                    <h2 class="pixel-text text-lg">没有找到记录</h2>
                    <p class="">尝试更换筛选条件或搜索其他关键词</p>
                </div>
            </div>
        </section>
    </Layout>
</template>
