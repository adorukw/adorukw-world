import { request } from "@/shared/api/resource";
import type { Site, SystemInfo } from "../types";

export const systemApi = {
  systemInfo: () => request<SystemInfo>("/system/info"),
  site: () => request<Site>("/system/site"),
  saveSite: (data: Site) =>
    request<Site>("/system/site", { method: "PUT", body: JSON.stringify(data) }),
};
