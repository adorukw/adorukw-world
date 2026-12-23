<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import Layout from "@/modules/shell/components/Layout.vue";
import { dexApi } from "../api";
import { dexCategories } from "../constants";
import type { DexArchiveResponse } from "../types";
const all = ref<DexArchiveResponse[]>([]),
    year = ref(""),
    error = ref(""),
    loading = ref(true);
async function load() {
    error.value = "";
    loading.value = true;
    try {
        all.value = await dexApi.archives();
    } catch (e) {
        error.value = String(e);
    } finally {
        loading.value = false;
    }
}
onMounted(load);
const years = computed(() =>
    [
        ...new Set(
            all.value
                .flatMap((r) => [r.createdAt?.slice(0, 4), r.finishDate?.slice(0, 4)])
                .filter((s): s is string => !!s),
        ),
    ]
        .sort()
        .reverse(),
);
const entries = computed(() => all.value.filter((r) => !year.value || r.createdAt?.startsWith(year.value)));
function metrics(rows: DexArchiveResponse[]) {
    const rated = rows.flatMap((r) => (r.rating == null ? [] : [r.rating]));
    const done = rows.filter((r) => r.status === "completed").length;
    return {
        total: rows.length,
        done,
        percent: rows.length ? Math.round((100 * done) / rows.length) : 0,
        average: rated.length ? (rated.reduce((a, b) => a + b, 0) / rated.length).toFixed(1) : "—",
    };
}
const total = computed(() => metrics(entries.value));
const groups = computed(() =>
    dexCategories.map((c) => ({ ...c, ...metrics(entries.value.filter((r) => r.category === c.id)) })),
);
const trend = computed(() =>
    (year.value
        ? Array.from({ length: 12 }, (_, i) => year.value + "-" + String(i + 1).padStart(2, "0"))
        : years.value
    ).map((date) => ({
        date,
        added: all.value.filter((r) => r.createdAt?.startsWith(date)).length,
        finished: all.value.filter((r) => r.status === "completed" && r.finishDate?.startsWith(date)).length,
    })),
);
const peak = computed(() => Math.max(1, ...trend.value.flatMap((m) => [m.added, m.finished])));
const genres = computed(() => {
    const counts = new Map<string, number>();
    for (const row of entries.value)
        for (const g of row.genres) counts.set(g.name, (counts.get(g.name) ?? 0) + 1);
    return [...counts].sort((a, b) => b[1] - a[1]).slice(0, 8);
});
const ratings = computed(() =>
    ["未评分", "0–5", "6", "7", "8", "9", "10"].map((name, i) => ({
        name,
        count: entries.value.filter((r) =>
            r.rating == null ? i === 0 : Math.max(1, Math.floor(r.rating) - 4) === i,
        ).length,
    })),
);
</script>
<template>
    <Layout
        ><section class="wrap aw-stack py-6">
            <header class="dex-banner">
                <router-link class="dex-back" to="/dex">返回图鉴</router-link>
                <h1>图鉴统计</h1>
                <select v-model="year" aria-label="统计年份">
                    <option value="">所有年份</option>
                    <option v-for="y in years" :key="y">{{ y }}</option>
                </select>
            </header>
            <p v-if="loading" class="speech">读取图鉴中…</p>
            <p v-else-if="error" class="speech" role="alert">
                {{ error }} <button class="key" @click="load">重试</button>
            </p>
            <template v-else>
                <section class="panel aw-stack aw-panel">
                    <h2>
                        {{ year || "全部" }}收录 · {{ total.total }} 部 · 已完成 {{ total.done }} 部 · 均分
                        {{ total.average }}
                    </h2>
                    <p>按收录日期分组，完成率按当前状态计算。未评分作品不计入均分。</p>
                    <div class="aw-grid">
                        <router-link
                            v-for="c in groups"
                            :key="c.id"
                            :to="{ path: '/dex', query: { category: c.slug } }"
                            class="aw-metric"
                            :style="{ borderTop: '6px solid ' + c.color }"
                        >
                            <b>{{ c.name }} · {{ c.total }} 部</b>均分 {{ c.average }} · 完成
                            {{ c.percent }}%<progress max="100" :value="c.percent"
                        /></router-link>
                    </div>
                    <h2>常见题材</h2>
                    <div class="aw-row">
                        <span v-if="!genres.length">暂无题材</span
                        ><span class="key" v-for="[name, n] in genres" :key="name">{{ name }} × {{ n }}</span>
                    </div>
                </section>
                <div class="aw-grid">
                    <section class="panel aw-panel aw-stack">
                        <h2>评分分布</h2>
                        <div v-for="r in ratings" :key="r.name">
                            {{ r.name }} · {{ r.count }} 部<progress :max="total.total || 1" :value="r.count" />
                        </div>
                    </section>
                    <section class="panel aw-panel aw-stack">
                        <h2>收录与完成趋势</h2>
                        <small>完成按实际结束日期统计，含往年收录作品。</small>
                        <div v-for="m in trend" :key="m.date">
                            {{ m.date }} · 收录 {{ m.added }} / 完成 {{ m.finished
                            }}<progress style="accent-color: #4878b8" :max="peak" :value="m.added" /><progress
                                :max="peak"
                                :value="m.finished"
                            />
                        </div>
                    </section></div
            ></template></section
    ></Layout>
</template>
