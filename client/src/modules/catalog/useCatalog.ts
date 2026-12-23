import { computed, ref, shallowRef, watch } from "vue";
import { useRoute, useRouter, type LocationQueryRaw } from "vue-router";
import { dexApi } from "@/modules/dex/api";
import { postApi } from "@/modules/posts/api";
import { dexCategories, dexStatusName } from "@/modules/dex/constants";
import type { DexArchiveResponse } from "@/modules/dex/types";
import type { PostArchiveResponse } from "@/modules/posts/types";

export type Facet = { name: string; slug: string; color?: string };

export function useCatalogQuery() {
    const route = useRoute();
    const router = useRouter();
    const dexArchive = computed(() => route.name === "Archive" && route.query.type === "dex");
    const isDex = computed(() => route.name === "Dex" || dexArchive.value);
    const selectedTags = computed(() => {
        const tag = route.query.tag;
        return (Array.isArray(tag) ? tag : [tag]).filter((s): s is string => !!s);
    });

    function update(changes: LocationQueryRaw) {
        return router.replace({ query: { ...route.query, page: undefined, ...changes } });
    }
    function field(key: string) {
        return computed({
            get: () => typeof route.query[key] === "string" ? route.query[key] : "",
            set: (value: string) => { update({ [key]: value || undefined }); },
        });
    }
    function reset() {
        return router.replace({ query: dexArchive.value ? { type: "dex" } : {} });
    }
    return { isDex, selectedTags, update, field, reset };
}

function dexRecord(item: DexArchiveResponse) {
    // 历史条目没有收录时间。保留日期来源，避免把作品年份当作收录年份。
    const dates = [
        ["收录", item.createdAt], ["开始", item.startDate], ["完成", item.finishDate],
    ] as const;
    const date = dates.find(([, value]) => value && /^\d{4}-\d\d-\d\d/.test(value));
    return {
        id: item.id, slug: item.slug, title: item.title,
        date: date?.[1] ?? "", source: date?.[0] ?? "",
        category: dexCategories.find(c => c.id === item.category),
        tags: item.genres, dex: item,
        status: { id: item.status, name: dexStatusName(item.status, item.category) },
    };
}

function postRecord(post: PostArchiveResponse) {
    return {
        id: post.id, slug: post.slug, title: post.title, date: post.publishedAt ?? post.createdAt, source: "",
        category: post.category, tags: post.tags, post,
    };
}

// 仅短暂复用公开摘要。任何站内写操作都会使缓存失效。
const cache = new Map<string,{at:number; promise:Promise<unknown>}>();
window.addEventListener("adoru:changed",()=>cache.clear());
function summary<T>(key:string, load:()=>Promise<T>):Promise<T>{
    const existing=cache.get(key);
    if(existing && Date.now()-existing.at<30000)return existing.promise as Promise<T>;
    const promise=load().catch(e=>{cache.delete(key);throw e;});
    cache.set(key,{at:Date.now(),promise});
    return promise;
}

export function useCatalog() {
    const { isDex, field, selectedTags } = useCatalogQuery();
    const category = field("category");
    const keyword = field("q");
    const status = field("status");
    const favorite = field("favorite");
    const featured = field("featured");
    const posts = shallowRef<ReturnType<typeof postRecord>[]>();
    const dex = shallowRef<ReturnType<typeof dexRecord>[]>();
    const pending = ref({ posts: false, dex: false });
    const failed = ref({ posts: false, dex: false });
    const source = computed(() => isDex.value ? "dex" : "posts");
    const records = computed(() => (isDex.value ? dex.value : posts.value) ?? []);

    async function load() {
        const key = source.value;
        if (pending.value[key] || (isDex.value ? dex.value : posts.value)) return;
        pending.value[key] = true;
        failed.value[key] = false;
        try {
            if (key === "dex") {
                dex.value = (await summary("dex",dexApi.archives)).map(dexRecord);
            } else {
                posts.value = (await summary("posts",postApi.archives)).flatMap(group => group.posts.map(postRecord));
            }
        } catch {
            failed.value[key] = true;
        } finally {
            pending.value[key] = false;
        }
    }
    watch(source, load, { immediate: true });

    const filtered = computed(() => {
        const q = keyword.value.trim().toLowerCase();
        return records.value.filter(item => {
            if (category.value && category.value !== "all" && category.value !== item.category?.slug) return false;
            if (selectedTags.value.length && !item.tags.some(t => selectedTags.value.includes(t.slug))) return false;
            if ("post" in item && featured.value === "1" && !item.post.featured) return false;
            if ("dex" in item && favorite.value === "1" && !item.dex.favorite) return false;
            if ("status" in item && status.value && item.status?.id !== status.value) return false;
            return !q || [item.title, item.category?.name, ...item.tags.map(t => t.name),
                ...("post" in item ? [item.post.description] : [item.status?.name, item.dex.originalTitle, item.dex.creator, item.dex.platform, item.dex.country]),
            ].some(text => text?.toLowerCase().includes(q));
        });
    });

    return {
        records, filtered, load,
        loading: computed(() => pending.value[source.value]),
        error: computed(() => failed.value[source.value]),
    };
}
