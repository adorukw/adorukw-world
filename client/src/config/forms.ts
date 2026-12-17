import { postApi, postCategoryApi, postTagApi, dexApi, dexGenreApi, mediaApi, mediaTagApi } from "@/api";
import { dexCategories, dexStatuses } from "@/constants";
import type { FormField, MediaCreate } from "@/types";

const text = (key: string, label: string, required = true): FormField =>
    ({ key, label, type: "text", required, placeholder: "请输入" + label });
const area = (key: string, label: string, rows = 3, required = false): FormField =>
    ({ ...text(key, label, required), type: "textarea", rows });
const terms = (key: string, label: string, list: () => Promise<{ id: string; name: string; color?: string }[]>,
               multiple = true): FormField => ({
    key, label, type: multiple ? "multiSelect" : "select", required: !multiple,
    optionsGetter: async () => (await list()).map(({ id, name, color }) => ({ label: name, value: id, color })),
});
const title = [text("title", "标题"), text("slug", "别名")];
const cover: FormField = { key: "coverImage", type: "mediaPicker", label: "封面图片" };
const labels = (name: string, extra: FormField[] = []) => [
    text("name", name + "名称"), text("slug", name + "别名"), ...extra, text("color", name + "颜色", false),
];

function form<Create, Update>(api: { create: (value: Create) => Promise<unknown>;
    update: (id: string, value: Update) => Promise<unknown> }, fields: FormField[]) {
    return {
        create: { fields, saveApi: api.create },
        update: { fields: fields.filter(f => f.type !== "file"),
            saveApi: (value: Update, id: string) => api.update(id, value) },
    };
}

export const forms = {
    posts: form(postApi, [
        ...title, area("description", "文章描述"), area("content", "文章内容", 15, true), cover,
        text("sourceUrl", "来源链接", false),
        { key: "visibility", label: "可见范围", type: "select", required: true, defaultValue: "public",
            optionsGetter: async () => [{ label: "公开", value: "public" }, { label: "仅管理员", value: "private" }] },
        { key: "pinned", label: "置顶文章", type: "switch" },
        { key: "featured", label: "精选文章", type: "switch" },
        { key: "published", label: "立即发布", type: "switch" },
        terms("categoryId", "分类", postCategoryApi.list, false), terms("tagIds", "标签", postTagApi.list),
    ]),
    postCategories: form(postCategoryApi, labels("分类", [area("description", "分类描述"), text("icon", "分类图标", false), cover,
        { key: "sortOrder", label: "排序值（小的在前）", type: "number", required: true },
        { key: "visible", label: "在侧栏展示", type: "switch", defaultValue: true }])),
    postTags: form(postTagApi, labels("标签")),
    dexs: form(dexApi, [
        ...title, text("originalTitle", "作品原名", false), { ...cover, required: true },
        terms("category", "作品类型", async () => dexCategories, false),
        terms("status", "作品状态", async () => dexStatuses, false),
        { key: "rating", label: "作品评分（0–10，留空表示未评）", type: "number" },
        { key: "favorite", label: "标记为最爱", type: "switch" },
        { key: "progress", label: "当前进度", type: "number" },
        { key: "progressTotal", label: "总进度", type: "number" },
        text("progressUnit", "进度单位（集、页、小时等）", false),
        text("platform", "平台", false), text("country", "国家或地区", false),
        text("sourceUrl", "来源链接", false), area("privateNote", "私人备注（仅管理员可见）"),
        { key: "startDate", label: "开始日期", type: "date" },
        { key: "finishDate", label: "结束日期", type: "date" },
        area("comment", "作品评论"), area("summary", "作品简介", 10), text("creator", "作品创作者", false),
        { key: "year", label: "作品年份", type: "number" }, terms("genreIds", "流派", dexGenreApi.list),
    ]),
    dexGenres: form(dexGenreApi, labels("流派")),
    mediaTags: form(mediaTagApi, labels("标签")),
    medias: form({
        update: mediaApi.update,
        create: ({ title, slug, tagIds, filePath, fileSize, mimeType, mediaType, metaData, originalName, description, altText }: MediaCreate) =>
            mediaApi.create({ title, slug, tagIds, filePath, fileSize, mimeType, mediaType, metaData, originalName, description, altText }),
    }, [
        ...title, { key: "file", label: "上传文件", type: "file", required: true,
            accept: ".jpg,.jpeg,.png,.gif,.webp,.mp3,.wav,.flac,.pdf,.epub,.mobi", uploadApi: mediaApi.upload },
        text("altText", "图片替代文字", false), area("description", "媒体说明"),
        terms("tagIds", "标签", mediaTagApi.list),
    ]),
};
