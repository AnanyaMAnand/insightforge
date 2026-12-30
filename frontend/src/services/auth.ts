import api from "./api";

export interface AuthUser {
  id: string;
  name: string;
  email: string;
}

export interface AuthResponse {
  expires_at: string;
  user: AuthUser;
}

export async function register(name: string, email: string, password: string): Promise<AuthResponse> {
  const response = await api.post<AuthResponse>("/api/v1/auth/register", { name, email, password });
  return response.data;
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const response = await api.post<AuthResponse>("/api/v1/auth/login", { email, password });
  return response.data;
}

export async function logout(): Promise<void> {
  await api.post("/api/v1/auth/logout");
  localStorage.removeItem("insightforge_access_token");
  localStorage.removeItem("insightforge_user");
}

export function saveSession(response: AuthResponse) {
  localStorage.setItem("insightforge_user", JSON.stringify(response.user));
}
