import { defineConfig, loadEnv } from "vite";
import vue from "@vitejs/plugin-vue";
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath, URL } from "node:url";

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, process.cwd(), "");
    const base = (env.VITE_BASE_PATH || "/adoru-world/").replace(/\/*$/, "/");
    const target = env.DEV_PROXY_TARGET || "http://127.0.0.1:8001";
    const stripBase = (path: string) => path.slice(base.length - 1);
    return {
        base,
        plugins: [vue(), tailwindcss()],
        resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
        server: {
            port: 5174,
            strictPort: true,
            host: env.DEV_HOST || "127.0.0.1",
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
