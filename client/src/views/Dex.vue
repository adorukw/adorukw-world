<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import { moveFocus } from "@/utils/menuKeys";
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
    error,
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

function selectCategory(category: DexCategory | "all") {
    if (loading.value) return;
    selectedCategory.value = selectedCategory.value === category ? "all" : category;
}

const categoryIcons = {
    anime: "grass", movie: "cave", tv: "city", game: "mountain",
    book: "forest", music: "river", other: "water",
};
</script>

<template>
    <Layout>
        <section class="wrap dex-page">
            <header class="dex-banner">
                <h1><i class="sprite ball"></i>收藏图鉴</h1>
                <router-link class="pixel-btn-small" :to="{ name: 'Archive', query: {
                    type: 'dex',
                    category: selectedCategory === 'all' ? undefined : selectedCategory,
                    status: selectedStatus === 'all' ? undefined : selectedStatus,
                } }">按月归档</router-link>
                <dl class="dex-totals">
                    <div><dt>总计</dt><dd>{{ dexStats.total }}</dd></div>
                    <div><dt>已完成</dt><dd>{{ dexStats.byStatus.completed || 0 }}</dd></div>
                    <div><dt>平均评分</dt><dd>{{ dexStats.averageRating }}</dd></div>
                </dl>
            </header>

            <div class="dex-index" @keydown="moveFocus($event, 'button', true)" role="group" aria-label="图鉴分类">
                <button class="dex-type" :aria-pressed="selectedCategory === 'all'"
                    :aria-disabled="loading" @click="selectCategory('all')">
                    <i class="sprite folder"></i>
                    <span>全部</span>
                </button>
                <button v-for="cat in dexCategories" :key="cat.id" class="dex-type"
                    :data-category="cat.id" :aria-pressed="selectedCategory === cat.id"
                    :aria-disabled="loading" @click="selectCategory(cat.id)">
                    <i class="sprite" :class="categoryIcons[cat.id]"></i>
                    <span>{{ cat.name }} <small>{{ dexStats.byCategory[cat.slug] || 0 }}</small></span>
                </button>
            </div>

            <div class="dex-tools">
                <SearchInput v-model="searchQuery" placeholder="搜索图鉴…" @search="searchDex" />
                <DropdownMenu v-model="selectedStatus" :options="statusOptions"
                    :disabled="loading" placeholder="全部状态" width="w-44" />
                <div class="dex-modes" @keydown="moveFocus($event, 'button')" role="group" aria-label="视图切换">
                    <button v-for="mode in (['grid', 'list'] as const)" :key="mode"
                        class="key" :aria-pressed="viewMode === mode" @click="viewMode = mode">
                        <i :class="'dex-' + mode + '-icon'" aria-hidden="true"></i>
                        {{ mode === 'grid' ? '网格' : '列表' }}
                    </button>
                </div>
            </div>

            <div :class="viewMode === 'grid' ? 'dex-grid' : 'dex-list'"
                @keydown="moveFocus($event, 'a', viewMode === 'grid')">
                <DexCard v-for="(entry, index) in dexs" :key="entry.id" :entry="entry"
                    :index="index" :view-mode="viewMode" />
            </div>
            <div class="dex-end" aria-live="polite">
                <span v-if="loading"><i class="loading-spinner"></i>正在读取图鉴…</span>
                <button v-else-if="error" class="retry-btn" @click="loadMore()">读取失败，重试</button>
                <div v-else-if="!dexs.length" class="speech">没有找到记录，试试其他分类或状态。</div>
                <button v-else-if="hasMore" class="pixel-btn" @click="loadMore()">
                    加载更多（已显示 {{ dexs.length }} 条）
                </button>
                <span v-else>已加载全部 {{ dexs.length }} 条</span>
            </div>
        </section>
    </Layout>
</template>
