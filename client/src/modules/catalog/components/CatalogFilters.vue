<script setup lang="ts">
import { computed } from "vue";
import { useCatalogQuery, type Facet } from "../useCatalog";
import { dexStatuses, dexStatusName } from "@/modules/dex/constants";
import { moveFocus } from "@/shared/utils/menuKeys";
import PixelBadge from "@/shared/components/ui/PixelBadge.vue";

const props = defineProps<{ records: { category?: Facet | null; tags: Facet[] }[] }>();
const { isDex, selectedTags, field, update, reset } = useCatalogQuery();
const keyword = field("q");
const category = field("category");
const favorite = field("favorite");
const featured = field("featured");
const status = field("status");

function unique(items: Facet[]) {
    return [...new Map(items.map(item => [item.slug, item])).values()]
        .sort((a, b) => a.name.localeCompare(b.name, "zh-CN"));
}
const categories = computed(() => unique(props.records.flatMap(item => item.category ?? [])));
const tags = computed(() => unique(props.records.flatMap(item => item.tags)));
const activeTags = computed(() => tags.value.filter(t => selectedTags.value.includes(t.slug)));
function toggleTag(slug: string) {
    const tags = selectedTags.value;
    update({ tag: tags.includes(slug) ? tags.filter(t => t !== slug) : [...tags, slug] });
}
</script>

<template>
    <section class="panel filters catalog-filters" aria-label="筛选条件">
        <div class="catalog-tools">
            <input class="pixel-input" type="search" v-model="keyword" aria-label="关键词"
                :placeholder="isDex ? '查找作品、创作者、分类或流派' : '查找标题、摘要或标签'">
            <select v-if="isDex" class="pixel-input" aria-label="图鉴状态" v-model="status">
                <option value="">全部状态</option>
                <option v-for="s in dexStatuses" :key="s.id" :value="s.id">{{ dexStatusName(s.id, category) }}</option>
            </select>
            <button v-else class="key" :aria-pressed="featured === '1'" @click="featured = featured === '1' ? '' : '1'">
                <i class="sprite star"></i>只看精选
            </button>
            <slot name="sort" />
            <button class="pixel-btn-small" @click="reset">重置</button>
        </div>
        <button v-if="isDex" class="key" :aria-pressed="favorite === '1'" @click="favorite = favorite === '1' ? '' : '1'">
            <i class="sprite star"></i>只看最爱
        </button>
        <slot v-if="$slots.categories" name="categories" />
        <div v-else-if="categories.length" class="tags" @keydown="moveFocus($event, 'button')">
            <span>分类</span>
            <button :aria-pressed="!category || category === 'all'" @click="category = ''">
                <PixelBadge kind="category" name="全部" :active="!category || category === 'all'" />
            </button>
            <button v-for="c in categories" :key="c.slug" :aria-pressed="category === c.slug"
                @click="category = category === c.slug ? '' : c.slug">
                <PixelBadge kind="category" :name="c.name" :active="category === c.slug"
                    :data-category="isDex ? c.slug : undefined" :color="isDex ? undefined : c.color" />
            </button>
        </div>
        <details v-if="tags.length" class="catalog-tags">
            <summary>{{ isDex ? '流派' : '标签' }}
                <span v-if="!selectedTags.length">全部（{{ tags.length }}）</span>
                <span v-else>{{ activeTags.map(t => t.name).join('、') || '未知' }}</span>
            </summary>
            <div class="tags" @keydown="moveFocus($event, 'button')">
                <button v-for="tag in tags" :key="tag.slug" :aria-pressed="selectedTags.includes(tag.slug)"
                    @click="toggleTag(tag.slug)">
                    <PixelBadge :name="tag.name" :color="tag.color" :active="selectedTags.includes(tag.slug)" />
                </button>
                <button v-if="selectedTags.length" class="pixel-btn-small" @click="update({ tag: undefined })">清空</button>
                <span>多选时匹配任意一项</span>
            </div>
        </details>
        <slot />
    </section>
</template>
