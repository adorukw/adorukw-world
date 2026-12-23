<script setup lang="ts">
import Layout from "@/modules/shell/components/Layout.vue";
</script>
<template>
    <Layout
        ><section class="wrap panel aw-panel aw-stack">
            <h1 class="ribbon"><i class="sprite ball"></i>404 · 这里没有道路</h1>
            <p>地址可能已变更，试试搜索关键词。</p>
            <div class="aw-row">
                <router-link class="pixel-btn" to="/">返回真新镇</router-link
                ><router-link class="pixel-btn" to="/search">全站搜索</router-link>
            </div>
        </section></Layout
    >
</template>
