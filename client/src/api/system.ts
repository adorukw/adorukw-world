import { request } from "./resource";

type SystemInfo = { launchDate: string; version: string; uploads: boolean };

export const systemApi = {
  systemInfo: () => request<SystemInfo>("/system/info"),
};
