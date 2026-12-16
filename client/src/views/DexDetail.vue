<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { useRoute } from "vue-router";
import { moveFocus } from "@/utils/menuKeys";
import Layout from "@/components/layout/Layout.vue";
import DexCard from "@/components/ui/DexCard.vue";
import DexCover from "@/components/ui/DexCover.vue";
import DexRating from "@/components/ui/DexRating.vue";
import { dexCategories, dexStatuses } from "@/constants";
import { dexApi } from "@/api";
import type { DexResponse } from "@/types";

const route = useRoute();
const dex = ref<DexResponse | null>(null);
const relatedDexs = ref<DexResponse[]>([]);
const loading = ref(false);
const dexNumber = ref<string>();

watch(
    () => route.params.slug,
    async (slug, _, onCleanup) => {
        if (typeof slug !== "string") return;
        let current = true;
        onCleanup(() => { current = false; });
        // 编号来自当前列表，直接打开链接时没有对应的列表序号。
        dexNumber.value = window.history.state?.dexNumber;
        dex.value = null;
        relatedDexs.value = [];
        loading.value = true;
        try {
            const record = await dexApi.getBySlug(slug);
            if (current) dex.value = record;
        } catch {
            return;
        } finally {
            if (current) loading.value = false;
        }
        if (!current) return;
        const related = await dexApi.getRelated(slug).catch(() => []);
        if (current) relatedDexs.value = related;
    },
    { immediate: true },
);

const categoryInfo = computed(() => dexCategories.find(c => c.id === dex.value?.category));
const statusInfo = computed(() => dexStatuses.find(s => s.id === dex.value?.status));
</script>

<template>
    <Layout>
        <section class="wrap dex-page" :data-category="dex?.category">
            <header class="dex-banner">
                <router-link to="/dex" class="dex-back">返回图鉴</router-link>
                <span><i class="dex-ball"></i>{{ dexNumber ? "No." + dexNumber : "作品资料" }}</span>
            </header>

            <article v-if="dex" class="dex-record dex-frame" :key="dex.slug">
                <div class="record-data">
                    <DexCover :src="dex.coverImage" poster />
                    <div class="record-profile">
                        <div class="slot-header">
                            <span class="dex-label">{{ categoryInfo?.name }}</span>
                            <span class="dex-status" :data-status="dex.status">{{ statusInfo?.name }}</span>
                        </div>
                        <h1>{{ dex.title }}</h1>
                        <p v-if="dex.originalTitle">{{ dex.originalTitle }}</p>
                        <dl>
                            <dt>评分</dt><dd><DexRating :rating="dex.rating" /></dd>
                            <template v-if="dex.creator"><dt>创作者</dt><dd>{{ dex.creator }}</dd></template>
                            <template v-if="dex.year"><dt>年份</dt><dd>{{ dex.year }}</dd></template>
                            <template v-if="dex.genres?.length">
                                <dt>题材</dt><dd>{{ dex.genres.map(g => g.name).join("、") }}</dd>
                            </template>
                            <template v-if="dex.startDate"><dt>开始日期</dt><dd>{{ dex.startDate }}</dd></template>
                            <template v-if="dex.finishDate"><dt>结束日期</dt><dd>{{ dex.finishDate }}</dd></template>
                        </dl>
                    </div>
                </div>
                <section v-if="dex.summary" class="record-memo">
                    <h2><i class="sprite book"></i>作品简介</h2>
                    <p>{{ dex.summary }}</p>
                </section>
                <section v-if="dex.comment" class="record-memo">
                    <h2><i class="sprite leaf"></i>个人短评</h2>
                    <p>{{ dex.comment }}</p>
                </section>
            </article>
            <div v-else class="speech">{{ loading ? "正在读取资料…" : "无法读取这条记录。" }}</div>

            <template v-if="relatedDexs.length">
                <h2 class="dex-related"><i class="sprite ball"></i>相关推荐</h2>
                <div class="dex-grid" @keydown="moveFocus($event, 'a', true)">
                    <DexCard v-for="(entry,index) in relatedDexs" :key="entry.id" :entry="entry"
                        :index="index" view-mode="grid" />
                </div>
            </template>
        </section>
    </Layout>
</template>
