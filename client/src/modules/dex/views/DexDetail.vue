<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { useRoute } from "vue-router";
import { moveFocus } from "@/shared/utils/menuKeys";
import Layout from "@/modules/shell/components/Layout.vue";
import DexCard from "../components/DexCard.vue";
import DexCover from "../components/DexCover.vue";
import DexRating from "../components/DexRating.vue";
import LinkedContent from "@/modules/library/components/LinkedContent.vue";
import DexProgress from "../components/DexProgress.vue";
import { dexCategories, dexStatusName } from "../constants";
import { detailFields } from "../config";
import { dexApi } from "../api";
import { useDetail } from "@/shared/composables/useDetail";

const route = useRoute();
const { record: dex, related: relatedDexs, loading, error, missing, reload } = useDetail(dexApi);
const dexNumber = ref<string>();
watch(() => route.params.slug, () => {
    dexNumber.value = window.history.state?.dexNumber;
}, { immediate: true });

const categoryInfo = computed(() => dexCategories.find(c => c.id === dex.value?.category));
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
                    <DexCover :src="dex.coverImage" :alt="dex.coverAlt" poster />
                    <div class="record-profile">
                        <div class="slot-header">
                            <span class="dex-label">{{ categoryInfo?.name }}</span>
                            <span class="dex-status" :data-status="dex.status">{{ dexStatusName(dex.status, dex.category) }}</span>
                        </div>
                        <h1><i v-if="dex.favorite" class="sprite star" title="最爱"></i>{{ dex.title }}</h1>
                        <p v-if="dex.originalTitle">{{ dex.originalTitle }}</p>
                        <DexProgress :entry="dex" />
                        <dl>
                            <template v-if="dex.platform"><dt>平台</dt><dd>{{ dex.platform }}</dd></template>
                            <template v-if="dex.country"><dt>地区</dt><dd>{{ dex.country }}</dd></template>
                            <template v-for="field in detailFields[dex.category]" :key="field.key">
                                <template v-if="dex.details?.[field.key]!=null"><dt>{{field.label}}</dt><dd>{{dex.details[field.key]}}</dd></template>
                            </template>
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
                <LinkedContent kind="dex" :slug="dex.slug" :source="dex.sourceUrl" />
            </article>
            <div v-else class="speech">{{ loading ? "正在读取资料…" : missing ? "这条图鉴不存在。" : error }} <button v-if="!loading && !missing" class="pixel-btn-small" @click="reload">重试</button></div>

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
