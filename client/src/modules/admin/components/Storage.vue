<script setup lang="ts">
import { ref } from "vue";
import { request } from "@/shared/api/resource";
import { options, confirmAction, announce } from "@/shared/utils/feedback";
type FileInfo = { path: string; size: number; checksum: string };
type Report = {
    total: number;
    sizes: Record<string, number>;
    missing: string[];
    changed: string[];
    inline: string[];
    orphans: FileInfo[];
    duplicates: string[][];
    isolated: string[];
};
const report = ref<Report>(),
    busy = ref(false),
    error = ref("");
const labels = {
    missing: "记录指向的文件缺失",
    changed: "文件校验不符",
    inline: "在正文、历史或设置中出现",
    duplicates: "重复文件组",
};
const mb = (n: number) => (n / 1048576).toFixed(2) + " MiB";
async function scan() {
    busy.value = true;
    error.value = "";
    try {
        report.value = await request<Report>("/media/audit");
    } catch (e) {
        error.value = String(e);
    } finally {
        busy.value = false;
    }
}
async function move(path: string, checksum?: string) {
    if (
        !(await confirmAction(
            (checksum
                ? "请确认该文件不在未保存的表单或外部页面使用。隔离后将无法访问，继续隔离 "
                : "恢复至原路径 ") +
                path +
                "？",
        ))
    )
        return;
    busy.value = true;
    try {
        await request("/media/audit/move", {
            method: "POST",
            body: JSON.stringify({ path, checksum, restore: !checksum }),
        });
        announce(checksum ? "文件已隔离" : "已恢复");
        await scan();
    } catch (e) {
        error.value = String(e);
    } finally {
        busy.value = false;
    }
}
</script>
<template>
    <section class="panel aw-panel aw-stack" style="overflow-wrap: anywhere">
        <h2>文件检查</h2>
        <label
            ><input type="checkbox" v-model="options.webp" /> 本机上传 JPEG 或静态 PNG 时尝试 WebP
            压缩（仅保留更小的版本，可能损失细节与元数据）</label
        >
        <p>逐个校验上传目录。扫描只读，建议在无人上传时使用。媒体记录、封面、历史版本与正文中的文件会保留。</p>
        <button class="pixel-btn" :disabled="busy" @click="scan">
            {{ busy ? "处理中…" : "扫描上传目录" }}
        </button>
        <p v-if="error" class="aw-alert" role="alert">{{ error }}</p>
        <template v-if="report">
            <h3>上传目录合计 {{ mb(report.total) }}</h3>
            <div class="aw-row">
                <span class="aw-metric" v-for="(size, key) in report.sizes" :key="key"
                    >{{ key }} · {{ mb(size) }}</span
                >
            </div>
            <details v-for="(name, key) in labels" :key="key">
                <summary>{{ name }} · {{ report[key].length }}</summary>
                <p v-for="row in report[key]" :key="String(row)">
                    {{ Array.isArray(row) ? row.join(" / ") : row }}
                </p>
            </details>
            <h3>未登记且未发现引用 · {{ report.orphans.length }}</h3>
            <p class="aw-row" v-for="row in report.orphans" :key="row.path">
                {{ row.path }} · {{ mb(row.size)
                }}<button class="key" :disabled="busy" @click="move(row.path, row.checksum)">隔离</button>
            </p>
            <h3>已隔离 · {{ report.isolated.length }}</h3>
            <p class="aw-row" v-for="row in report.isolated" :key="row">
                {{ row }} <button class="key" :disabled="busy" @click="move(row)">恢复</button>
            </p>
        </template>
    </section>
</template>
