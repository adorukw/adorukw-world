import { request } from "./resource";

type SystemInfo = { launchDate: string; version: string; uploads: boolean; isolated: boolean; aiEnabled: boolean; maxBackupBytes: number };

export const systemApi = {
  systemInfo: () => request<SystemInfo>("/system/info"),
};
