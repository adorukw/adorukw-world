import type { DexCategory } from "@/types";
type Field = { key: string; label: string; type: string; min?: number; max?: number; step?: number };
const text = (key: string, label: string): Field => ({ key, label, type: "text" });
const num = (key: string, label: string, min = 1, step = 1, max = 1000000): Field => ({
    key,
    label,
    type: "number",
    min,
    step,
    max,
});
const release = { key: "releaseDate", label: "发行日期", type: "date" };
const show = [num("seasons", "季数"), num("episodes", "集数"), text("studio", "制作公司")];
export const detailFields: Record<DexCategory, Field[]> = {
    anime: show,
    tv: show,
    other: [],
    game: [
        num("hours", "游玩时长（小时）", 0, 0.1),
        num("clears", "通关次数", 0),
        num("achievements", "成就率（%）", 0, 0.1, 100),
    ],
    movie: [text("director", "导演"), num("minutes", "片长（分钟）"), release],
    book: [text("publisher", "出版社"), text("isbn", "ISBN"), num("pages", "页数")],
    music: [text("album", "专辑"), num("tracks", "曲目数"), release],
};
