import { request } from "@/shared/api/resource";
import { queryString, type Page, type PageRequest } from "@/shared/api/http";

export type Role = "admin" | "user";
export type Profile = { nickname: string | null; avatar: string | null; bio: string | null };
export type User = Profile & {
  id: string; username: string; role: Role; active: boolean;
  createdAt: string | null; updatedAt: string | null; lastLoginAt: string | null;
};
type Credentials = { username: string; password: string };
type Session = { user: User | null; needsSetup: boolean };

export const authApi = {
  session: () => request<Session>("/auth/session"),
  login: (credentials: Credentials) =>
    request<User>("/auth/login", { method: "POST", body: JSON.stringify(credentials) }),
  setup: (data: Credentials & { code: string }) =>
    request<User>("/auth/setup", { method: "POST", body: JSON.stringify(data) }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
  profile: (data: Profile) => request<User>("/auth/profile", { method: "PUT", body: JSON.stringify(data) }),
  changePassword: (currentPassword: string, password: string) =>
    request<void>("/auth/password", { method: "PUT", body: JSON.stringify({ currentPassword, password }) }),
};

export const userApi = {
  page: (params: PageRequest) => request<Page<User>>("/users" + queryString(params)),
  create: (data: Credentials & { role: Role }) =>
    request<User>("/users", { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: Partial<Profile> & { role?: Role; active?: boolean; password?: string }) =>
    request<User>("/users/" + encodeURIComponent(id), { method: "PUT", body: JSON.stringify(data) }),
  delete: (id: string) => request<void>("/users/" + encodeURIComponent(id), { method: "DELETE" }),
};
