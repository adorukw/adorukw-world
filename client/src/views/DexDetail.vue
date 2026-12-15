<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { useRoute } from "vue-router";
import Layout from "@/components/layout/Layout.vue";
import { dexCategories, dexStatuses } from "@/constants";
import { useDexStore } from "@/store";
import type { DexResponse } from "@/types";
import DexCard from "@/components/ui/DexCard.vue";

const dexStore = useDexStore();

const route = useRoute();

const dex = ref<DexResponse | null>(null);
const relatedDexs = ref<DexResponse[]>([]);

watch(
    () => route.params.slug,
    async (newSlug) => {
        if (!newSlug) return;
        const slug = newSlug as string;

        await dexStore.getDexBySlug(slug);
        dex.value = dexStore.currentDex;

        await dexStore.getRelatedDexs(slug);
        relatedDexs.value = dexStore.relatedDexs;
    },
    { immediate: true },
);

const dexIndex = computed(() => {
    if (!dex.value) return 0;
    return dexStore.dexs.findIndex((e) => e.id === dex.value!.id) + 1;
});

const categoryInfo = computed(() => {
    return dexCategories.find((c) => c.id === dex.value?.category);
});
const statusInfo = computed(() => {
    return dexStatuses.find((s) => s.id === dex.value?.status);
});

const failedCover = ref<string>();
</script>

<template>
    <Layout>
        <section class="wrap">
            <header class="dex-totals">
                <router-link to="/dex">◀ 返回图鉴</router-link>
                <span>作品资料</span>
            </header>
            <article v-if="dex" class="dex-record">
                <div class="record-data">
                    <div class="record-cover">
                        <img v-if="dex.coverImage && failedCover !== dex.coverImage" :src="dex.coverImage"
                            :alt="dex.title" @error="failedCover = dex.coverImage">
                        <i v-else class="sprite ball"></i>
                    </div>
                    <div>
                        <div class="meta">
                            <span v-if="dexIndex">No.{{ String(dexIndex).padStart(3, "0") }}</span>
                            <span>{{ categoryInfo?.name }}</span>
                            <span class="tag">{{ statusInfo?.name }}</span>
                        </div>
                        <h1>{{ dex.title }}</h1>
                        <p v-if="dex.originalTitle">{{ dex.originalTitle }}</p>
                        <dl>
                            <template v-if="dex.creator"><dt>创作者</dt><dd>{{ dex.creator }}</dd></template>
                            <template v-if="dex.year"><dt>年份</dt><dd>{{ dex.year }}</dd></template>
                            <template v-if="dex.rating"><dt>评分</dt><dd>{{ dex.rating }}</dd></template>
                            <template v-if="dex.startDate"><dt>开始日期</dt><dd>{{ dex.startDate }}</dd></template>
                            <template v-if="dex.finishDate"><dt>结束日期</dt><dd>{{ dex.finishDate }}</dd></template>
                            <template v-if="dex.genres?.length">
                                <dt>题材</dt><dd>{{ dex.genres.map(g => g.name).join("、") }}</dd>
                            </template>
                        </dl>
                    </div>
                </div>
                <div v-if="dex.summary || dex.comment" class="record-memo">
                    <template v-if="dex.summary"><h2>作品简介</h2><p>{{ dex.summary }}</p></template>
                    <template v-if="dex.comment"><h2>短评</h2><p>{{ dex.comment }}</p></template>
                </div>
            </article>
            <div v-else class="speech">{{ dexStore.loading ? "正在读取资料…" : "没有找到这条记录。" }}</div>
            <template v-if="relatedDexs.length">
                <h2 class="dex-totals">相关推荐</h2>
                <div class="dex-grid">
                    <DexCard v-for="(entry,index) in relatedDexs" :key="entry.id" :entry="entry"
                        :index="index" view-mode="grid" />
                </div>
            </template>
        </section>
    </Layout>
</template>
