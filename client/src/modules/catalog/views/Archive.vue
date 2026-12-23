<script setup lang="ts">
import { computed } from "vue";
import Layout from "@/modules/shell/components/Layout.vue";
import CatalogFilters from "@/modules/catalog/components/CatalogFilters.vue";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";
import { useCatalog, useCatalogQuery } from "../useCatalog";
import { moveFocus } from "@/shared/utils/menuKeys";

const { records, filtered, loading, error, load } = useCatalog();
const { isDex, field, reset } = useCatalogQuery();
const from = field("from");
const to = field("to");
const year = field("year");
const order = field("order");
const invalidRange = computed(() => from.value && to.value && from.value > to.value);
const years = computed(() => [...new Set(records.value.map(item => item.date.slice(0, 4)))]
    .sort((a, b) => b.localeCompare(a)));

const entries = computed(() => filtered.value.filter(item => {
    const date = item.date.slice(0, 10);
    if (year.value && year.value !== (date.slice(0, 4) || "unknown")) return false;
    if (!date) return !from.value && !to.value;
    return (!from.value || date >= from.value) && (!to.value || date <= to.value);
}).sort((a, b) => {
    if (!a.date || !b.date) return Number(!a.date) - Number(!b.date);
    return (order.value === "asc" ? 1 : -1) * a.date.localeCompare(b.date)
        || a.title.localeCompare(b.title, "zh-CN");
}));

const groups = computed(() => {
    const years = new Map<string, Map<string, typeof entries.value>>();
    for (const item of entries.value) {
        const y = item.date.slice(0, 4);
        const month = item.date.slice(5, 7);
        if (!years.has(y)) years.set(y, new Map());
        const months = years.get(y)!;
        if (!months.has(month)) months.set(month, []);
        months.get(month)!.push(item);
    }
    return years;
});
</script>

<template>
    <Layout>
        <div class="wrap catalog">
            <header class="route-title">
                <h1><i class="sprite folder"></i>归档</h1>
                <div class="switches" aria-label="归档类型" role="group" @keydown="moveFocus($event, 'button')">
                    <button :aria-pressed="!isDex" @click="isDex && $router.push('/archive')">文章</button>
                    <button :aria-pressed="isDex" @click="!isDex && $router.push('/archive?type=dex')">图鉴</button>
                </div>
                <p v-if="!loading && !error" aria-live="polite">{{ entries.length }} / {{ records.length }} {{ isDex ? '项' : '篇' }}</p>
            </header>
            <CatalogFilters :records="records" :key="String(isDex)">
                <template #sort>
                    <select class="pixel-input" v-model="order" aria-label="归档排序">
                        <option value="">从新到旧</option>
                        <option value="asc">从旧到新</option>
                    </select>
                </template>
                <div class="catalog-dates">
                    <select class="pixel-input" v-model="year" aria-label="归档年份">
                        <option value="">全部年份</option>
                        <option v-for="y in years" :key="y" :value="y || 'unknown'">{{ y ? y + ' 年' : '日期不详' }}</option>
                    </select>
                    <label>从 <input class="pixel-input" type="date" v-model="from" :max="to" /></label>
                    <label>到 <input class="pixel-input" type="date" v-model="to" :min="from" /></label>
                    <span v-if="isDex">按收录日归档，旧条目优先用开始日，其次用完成日。</span>
                </div>
            </CatalogFilters>
            <p v-if="loading" role="status" class="speech"><i class="sprite ball loading-spinner"></i>正在读取归档…</p>
            <p v-else-if="error" class="speech" role="alert">归档读取失败 <button class="pixel-btn" @click="load">重试</button></p>
            <p v-else-if="invalidRange" class="speech" role="alert">开始日期不能晚于结束日期。</p>
            <p v-else-if="!entries.length" class="speech" role="status">
                {{ records.length ? '没有符合条件的记录。' : '暂无归档。' }}
                <button v-if="records.length" class="pixel-btn" @click="reset">清除筛选</button>
            </p>
            <section v-for="[y, months] in groups" :key="(isDex ? 'dex' : 'posts') + y" class="archive-year">
                <h2><i class="sprite" :class="isDex ? 'ball' : 'mail'"></i>{{ y ? y + ' 年' : '日期不详' }}</h2>
                <div class="panel archive-sheet">
                    <details v-for="[month, items] in months" :key="month" class="archive-month" open>
                        <summary>{{ month ? month + ' 月' : '未标日期' }} <span>{{ items.length }} {{ isDex ? '项' : '篇' }}</span></summary>
                        <div class="archive-lines" @keydown="moveFocus($event, 'a')">
                            <router-link v-for="item in items" :key="item.id"
                                :to="{ name: isDex ? 'DexDetail' : 'Post', params: { slug: item.slug } }">
                                <time v-if="item.date" :datetime="item.date.slice(0, 10)">{{ item.date.slice(5, 10) }} {{ item.source }}</time>
                                <span v-else>待补充</span>
                                <span class="archive-title">{{ item.title }}</span>
                                <div class="tags">
                                    <PixelBadge v-if="item.category" kind="category" :name="item.category.name"
                                        :data-category="isDex ? item.category.slug : undefined" :color="isDex ? undefined : item.category.color" />
                                    <template v-if="'post' in item">
                                        <i v-if="item.post.featured" class="sprite star" role="img" aria-label="精选"></i>
                                        <span>{{ item.post.readingTime }} 分钟</span>
                                    </template>
                                    <PixelBadge v-else-if="item.status" kind="status" :status="item.status.id" :name="item.status.name" />
                                    <PixelBadge v-for="t in item.tags.slice(0, 2)" :key="t.slug" :name="t.name" :color="t.color" />
                                </div>
                            </router-link>
                        </div>
                    </details>
                </div>
            </section>
        </div>
    </Layout>
</template>
