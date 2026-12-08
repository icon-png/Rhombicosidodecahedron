import type {
  LoginRequest,
  MessageResponse,
  PingResponse,
  RegisterRequest,
  TokenResponse,
  User,
} from "../../types/auth";
import { apiFetch } from "../client";

export function login(payload: LoginRequest): Promise<TokenResponse> {
  return apiFetch<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function register(payload: RegisterRequest): Promise<User> {
  return apiFetch<User>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function refresh(): Promise<TokenResponse> {
  return apiFetch<TokenResponse>("/auth/refresh", { method: "POST" });
}

export function me(token: string): Promise<User> {
  return apiFetch<User>("/auth/me", { token });
}

export function logout(): Promise<MessageResponse> {
  return apiFetch<MessageResponse>("/auth/logout", { method: "POST" });
}

export function adminPing(token: string): Promise<PingResponse> {
  return apiFetch<PingResponse>("/admin/ping", { token });
}
