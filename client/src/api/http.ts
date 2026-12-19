export type Query = Record<string, string | number | boolean | undefined>;
export type PageRequest = {
    q?: string;
    trash?: boolean;
    skip?: number;
    limit?: number;
    order?: "asc" | "desc";
};
export type Page<T> = { items: T[]; total: number; skip: number; limit: number };

export function queryString(query: Query = {}) {
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(query)) {
        if (value !== undefined && value !== "") params.set(key, String(value));
    }
    return params.size ? "?" + params : "";
}

export class ApiError extends Error {
    status: number;
    code: string;

    constructor(status: number, code: string, message: string) {
        super(message);
        this.status = status;
        this.code = code;
    }
}

export function createRequest(base: string, send: typeof fetch = fetch, onUnauthorized?: () => void) {
    return async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
        const headers = new Headers(options.headers);
        if (typeof options.body === "string") headers.set("Content-Type", "application/json");
        if (!["GET", "HEAD"].includes((options.method ?? "GET").toUpperCase())) {
            headers.set("X-Adoru-Request", "1");
        }
        const timeout = AbortSignal.timeout(
            options.body instanceof FormData || path.endsWith("/export") || path.endsWith("/audit")
                ? 180000
                : path.endsWith("/ask")
                  ? 35000
                  : 15000,
        );
        const signal = options.signal ? AbortSignal.any([timeout, options.signal]) : timeout;
        let response: Response;
        try {
            response = await send(base + path, { ...options, signal, credentials: "include", headers });
        } catch (error) {
            if (options.signal?.aborted) throw error;
            throw new ApiError(
                0,
                timeout.aborted ? "TIMEOUT" : "OFFLINE",
                timeout.aborted ? "请求超时，请重试" : "连接中断，请检查网络后重试",
            );
        }
        if (
            response.ok &&
            !["GET", "HEAD"].includes((options.method ?? "GET").toUpperCase()) &&
            typeof window !== "undefined" &&
            !path.endsWith("/preview")
        ) {
            window.dispatchEvent(new Event("adoru:changed"));
        }
        if (response.status === 401 && path !== "/auth/login") onUnauthorized?.();
        if (response.status === 204) return undefined as T;
        if (response.ok && response.headers.get("Content-Type")?.split(";")[0] === "application/zip") {
            return response as T;
        }
        const body = await response.json().catch(() => null);
        if (!response.ok) {
            const error = body?.error;
            const issue = error?.details?.[0];
            const message = issue ? [issue.field, issue.message].join(" ") : error?.message;
            const fallback =
                response.status === 413 ? "文件超过上传限制，请检查服务器配置" : "请求失败 " + response.status;
            throw new ApiError(response.status, error?.code || "HTTP_ERROR", message || fallback);
        }
        if (!body || typeof body !== "object" || !("data" in body)) {
            throw new ApiError(response.status, "INVALID_RESPONSE", "接口响应格式错误，请检查 API 版本");
        }
        return body.data;
    };
}
