import { request } from "@/shared/api/resource";

export type Counts = Record<string, number>;
export type Preview = { counts: Counts; files: number; missingFiles: number; digest: string };
export type ImportMode = "append" | "replace";
export type ClearScope = "content" | "all";

const path = "/system/data";

function upload(file: File) {
  const body = new FormData();
  body.append("file", file);
  return body;
}

export const backupApi = {
  counts: () => request<Counts>(path),
  async download() {
    const response = await request<Response>(path + "/export");
    if (!(response instanceof Response)) throw new Error("下载失败，服务器未返回 ZIP 文件");
    const blob = await response.blob();
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "adoruworld-" + new Date().toISOString().slice(0, 19).replaceAll(":", "-") + ".zip";
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    return {missing: Number(response.headers.get("X-Missing-Files")), large:response.headers.get("X-Backup-CLI")==="1"};
  },
  preview: (file: File) => request<Preview>(path + "/preview", { method: "POST", body: upload(file) }),
  restore(file: File, digest: string, mode: ImportMode, confirmation: string, allowMissing: boolean) {
    const body = upload(file);
    body.append("digest", digest);
    body.append("mode", mode);
    body.append("allowMissing", String(allowMissing));
    body.append("confirmation", confirmation);
    return request<void>(path + "/import", { method: "POST", body });
  },
  clear: (scope: ClearScope, confirmation: string) => request<void>(path + "/clear", {
    method: "POST", body: JSON.stringify({ scope, confirmation }),
  }),
};
