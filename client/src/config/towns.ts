// 同一栏目的列表和详情共用地图，首个路由供设置页生成预览标题。
export const towns = [
  { id: "celadon", name: "玉虹市", routes: ["Home"] },
  { id: "vermilion", name: "枯叶市", routes: ["Posts", "Post"] },
  { id: "cerulean", name: "华蓝市", routes: ["Notes", "NoteDetail"] },
  { id: "fuchsia", name: "浅红市", routes: ["Dex", "DexDetail"] },
  { id: "lavender", name: "紫苑镇", routes: ["Archive"] },
  { id: "saffron", name: "金黄市", routes: ["Project"] },
  { id: "pewter", name: "深灰市", routes: ["Admin"] },
  { id: "viridian", name: "常青市", routes: ["Search", "PostSearch"] },
  { id: "cinnabar", name: "红莲镇", routes: ["Settings"] },
];

export function townForRoute(routeName: string) {
  return towns.find(town => town.routes.includes(routeName)) ?? towns[0];
}
