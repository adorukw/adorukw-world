<script setup lang="ts">
import { PAGE_SIZE } from "@/shared/config/runtime";
import { ref, computed, watch } from "vue";
import { useRoute } from "vue-router";
import { moveFocus } from "@/shared/utils/menuKeys";
import Layout from "@/modules/shell/components/Layout.vue";
import CatalogFilters from "@/modules/catalog/components/CatalogFilters.vue";
import DexCard from "@/modules/dex/components/DexCard.vue";
import { dexCategories } from "@/modules/dex/constants";
import { useCatalog, useCatalogQuery } from "../useCatalog";

const route = useRoute();
const { records, filtered, loading, error, load } = useCatalog();
const { field, reset } = useCatalogQuery();
const category = field("category");
const sort = field("sort");
const viewMode = ref<"grid" | "list">("grid");
const archiveLink = computed(() => {
    const { category, tag, q, status, favorite } = route.query;
    return { name: "Archive", query: { type: "dex", category, tag, q, status, favorite } };
});

const stats = computed(() => {
    const byCategory: Record<string, number> = {};
    let completed = 0;
    let rating = 0, rated = 0;
    for (const item of records.value) {
        if (!("dex" in item)) continue;
        const entry = item.dex;
        byCategory[entry.category] = (byCategory[entry.category] ?? 0) + 1;
        if (entry.status === "completed") completed++;
        if (entry.rating != null) { rated++; rating += entry.rating; }
    }
    return { byCategory, completed, average: rated ? (rating / rated).toFixed(1) : "—" };
});

const titleOrder = new Intl.Collator("zh-CN");
const entries = computed(() => filtered.value.flatMap(item => "dex" in item ? [item.dex] : [])
    .sort((a, b) => {
        if (sort.value === "rating" && a.rating !== b.rating) return (b.rating ?? -1) - (a.rating ?? -1);
        if (sort.value === "year" && a.year !== b.year) return (b.year ?? 0) - (a.year ?? 0);
        return titleOrder.compare(a.title, b.title);
    }));
const pageSize: number = PAGE_SIZE.catalog;
const limit = ref(pageSize);
const visible = computed(() => entries.value.slice(0, limit.value));
watch(entries, () => { limit.value = pageSize; });

const categoryIcons = {
    anime: "grass", movie: "cave", tv: "city", game: "mountain",
    book: "forest", music: "river", other: "water",
};
</script>

<template>
    <Layout>
        <section class="wrap dex-page">
            <header class="dex-banner">
                <h1><i class="sprite ball"></i>收藏图鉴</h1><router-link class="key" to="/stats/dex">年度统计</router-link>
                <router-link class="pixel-btn-small" :to="archiveLink">按月归档</router-link>
                <dl class="dex-totals">
                    <div><dt>总计</dt><dd>{{ records.length }}</dd></div>
                    <div><dt>已完成</dt><dd>{{ stats.completed }}</dd></div>
                    <div><dt>平均评分</dt><dd>{{ stats.average }}</dd></div>
                </dl>
            </header>

            <CatalogFilters :records="records">
                <template #sort>
                    <select class="pixel-input" v-model="sort" aria-label="图鉴排序">
                        <option value="">标题顺序</option>
                        <option value="rating">评分最高</option>
                        <option value="year">年份最新</option>
                    </select>
                </template>
                <template #categories>
                    <div class="dex-index" @keydown="moveFocus($event, 'button', true)" role="group" aria-label="图鉴分类">
                        <button class="dex-type" :aria-pressed="!category || category === 'all'" @click="category = ''">
                            <i class="sprite folder"></i>
                            <span>全部</span>
                        </button>
                        <button v-for="cat in dexCategories" :key="cat.id" class="dex-type"
                            :data-category="cat.id" :aria-pressed="category === cat.slug"
                            @click="category = category === cat.slug ? '' : cat.slug">
                            <i class="sprite" :class="categoryIcons[cat.id]"></i>
                            <span>{{ cat.name }} <small>{{ stats.byCategory[cat.slug] || 0 }}</small></span>
                        </button>
                    </div>
                </template>
                <div class="dex-modes" @keydown="moveFocus($event, 'button')" role="group" aria-label="视图切换">
                    <span role="status">{{ entries.length }} / {{ records.length }} 项</span>
                    <button v-for="mode in (['grid', 'list'] as const)" :key="mode"
                        class="key" :aria-pressed="viewMode === mode" @click="viewMode = mode">
                        <i :class="'dex-' + mode + '-icon'" aria-hidden="true"></i>
                        {{ mode === 'grid' ? '网格' : '列表' }}
                    </button>
                </div>
            </CatalogFilters>

            <div :class="viewMode === 'grid' ? 'dex-grid' : 'dex-list'"
                @keydown="moveFocus($event, 'a', viewMode === 'grid')">
                <DexCard v-for="(entry, index) in visible" :key="entry.id" :entry="entry"
                    :index="index" :view-mode="viewMode" />
            </div>
            <div class="dex-end" aria-live="polite">
                <span v-if="loading"><i class="loading-spinner"></i>正在读取图鉴…</span>
                <button v-else-if="error" class="retry-btn" @click="load">读取失败，重试</button>
                <div v-else-if="!entries.length" class="speech">
                    {{ records.length ? '没有符合条件的作品。' : '还没有收录作品。' }}
                    <button v-if="records.length" class="pixel-btn" @click="reset">清除筛选</button>
                </div>
                <button v-else-if="visible.length < entries.length" class="pixel-btn" @click="limit += pageSize">
                    加载更多（已显示 {{ visible.length }} 条）
                </button>
                <span v-else>已加载全部 {{ visible.length }} 条</span>
            </div>
        </section>
    </Layout>
</template>
