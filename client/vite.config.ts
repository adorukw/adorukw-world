import { readFileSync, writeFileSync, unlinkSync } from "node:fs";
import { defineConfig, loadEnv, type Plugin } from "vite";
import vue from "@vitejs/plugin-vue";
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath, URL } from "node:url";

// Nginx 通过可选标记判断 Vite 是否就绪，避免每个静态请求都先连接空端口。
function readyMarker(file: string): Plugin {
    return {
        name: "adoru-dev-ready",
        apply: "serve",
        configureServer(server) {
            const token = "adoru-vite-" + process.pid;
            const http = server.httpServer;
            if (!http) return;
            function remove() {
                process.off("exit", remove);
                try {
                    if (readFileSync(file, "utf8") === token) unlinkSync(file);
                } catch {
                    /* 已移除 */
                }
            }
            http.once("listening", () => {
                if (server.config.server.port !== 5173) return;
                try {
                    writeFileSync(file, token, { flag: "wx" });
                    http.once("close", remove);
                    process.once("exit", remove);
                } catch {
                    server.config.logger.warn(
                        "未能创建 Vite 就绪标记，请检查文件权限或上次异常退出留下的标记。",
                    );
                }
            });
        },
    };
}

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, process.cwd(), "");
    const base = (env.VITE_BASE_PATH || "/adoru-world/").replace(/\/*$/, "/");
    const target =
        mode === "isolated" ? "http://127.0.0.1:8001" : env.DEV_PROXY_TARGET || "http://127.0.0.1:8000";
    const stripBase = (path: string) => path.slice(base.length - 1);
    return {
        base,
        plugins: [
            vue(),
            tailwindcss(),
            mode === "development" && env.DEV_READY_FILE ? readyMarker(env.DEV_READY_FILE) : false,
        ],
        resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
        server: {
            port: mode === "isolated" ? 5174 : 5173,
            strictPort: true,
            host: mode === "isolated" ? "127.0.0.1" : env.DEV_HOST || "127.0.0.1",
            allowedHosts: (env.DEV_ALLOWED_HOSTS || "")
                .split(",")
                .map((s) => s.trim())
                .filter(Boolean),
            proxy: {
                "/api/": { target, changeOrigin: true },
                "/uploads/": { target, changeOrigin: true },
                [base + "api/"]: { target, changeOrigin: true, rewrite: stripBase },
                [base + "uploads/"]: { target, changeOrigin: true, rewrite: stripBase },
            },
        },
    };
});
