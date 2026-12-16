import { request } from "./resource";
import { queryString, type Page, type PageRequest } from "./http";

export type Role = "admin" | "user";
export type User = { id: string; username: string; role: Role; active: boolean };
type Credentials = { username: string; password: string };
type Session = { user: User | null; needsSetup: boolean };

export const authApi = {
  session: () => request<Session>("/auth/session"),
  login: (credentials: Credentials) =>
    request<User>("/auth/login", { method: "POST", body: JSON.stringify(credentials) }),
  setup: (data: Credentials & { code: string }) =>
    request<User>("/auth/setup", { method: "POST", body: JSON.stringify(data) }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
  changePassword: (currentPassword: string, password: string) =>
    request<void>("/auth/password", { method: "PUT", body: JSON.stringify({ currentPassword, password }) }),
};

export const userApi = {
  page: (params: PageRequest) => request<Page<User>>("/users" + queryString(params)),
  create: (data: Credentials & { role: Role }) =>
    request<User>("/users", { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: { role?: Role; active?: boolean; password?: string }) =>
    request<User>("/users/" + encodeURIComponent(id), { method: "PUT", body: JSON.stringify(data) }),
  delete: (id: string) => request<void>("/users/" + encodeURIComponent(id), { method: "DELETE" }),
};
