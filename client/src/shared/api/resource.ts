import { API_URL } from "@/shared/config/runtime";
import { createRequest, queryString, type Page, type PageRequest, type Query } from "./http";

export const request = createRequest(API_URL, fetch, () => {
  window.dispatchEvent(new Event("adoru:session-expired"));
});

export function resource<Row, Create, Update>(path: string) {
  const key = (id: string) => path + "/" + encodeURIComponent(id);
  return {
    getById: (id: string) => request<Row>(key(id)),
    getBySlug: (slug: string,signal?:AbortSignal) => request<Row>(path + "/slug/" + encodeURIComponent(slug),{signal}),
    create: (data: Create) => request<Row>(path, { method: "POST", body: JSON.stringify(data) }),
    update: (id: string, data: Update) => request<Row>(key(id), { method: "PUT", body: JSON.stringify(data) }),
    delete: (id: string) => request<void>(key(id), { method: "DELETE" }),
  };
}

export function collection<Row, Create, Update, Filters extends Query>(path: string) {
  const page = (params?: Filters & PageRequest) => request<Page<Row>>(path + queryString(params));
  return {
    ...resource<Row, Create, Update>(path),
    page,
    list: async (params?: Filters & PageRequest) => (await page(params)).items,
  };
}

export function dictionary<Row, Create, Update>(path: string) {
  const list = () => request<Row[]>(path);
  return {
    ...resource<Row, Create, Update>(path),
    list,
    async page(): Promise<Page<Row>> {
      const items = await list();
      return { items, total: items.length, skip: 0, limit: items.length };
    },
  };
}
