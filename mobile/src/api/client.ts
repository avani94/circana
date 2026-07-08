import axios from "axios";
import Constants from "expo-constants";
import * as SecureStore from "expo-secure-store";

const API_URL = Constants.expoConfig?.extra?.apiUrl ?? "http://localhost:8000";

export const api = axios.create({ baseURL: API_URL });

api.interceptors.request.use(async (config) => {
  const token = await SecureStore.getItemAsync("circana_token");
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export async function saveToken(token: string) {
  await SecureStore.setItemAsync("circana_token", token);
}

export async function clearToken() {
  await SecureStore.deleteItemAsync("circana_token");
}

export const authApi = {
  signup: (email: string, password: string) => api.post("/auth/signup", { email, password }),
  login: (email: string, password: string) => api.post("/auth/login", { email, password }),
  me: () => api.get("/auth/me"),
};

export const cyclesApi = {
  start: (start_date: string) => api.post("/cycles/start", { start_date }),
  end: (end_date: string) => api.post("/cycles/end", { end_date }),
  current: () => api.get("/cycles/current"),
  history: () => api.get("/cycles/history"),
};

export const logsApi = {
  text: (content: Record<string, unknown>) => api.post("/logs/text", { content }),
  today: () => api.get("/logs/today"),
};

export const chatApi = {
  history: () => api.get("/chat/history"),
};

export const labsApi = {
  history: () => api.get("/labs/history"),
  biomarker: (name: string) => api.get(`/labs/biomarker/${name}`),
};

export const menopauseApi = {
  assessment: () => api.get("/menopause/assessment"),
  timeline: () => api.get("/menopause/timeline"),
};

export const insightsApi = {
  list: () => api.get("/insights"),
  upcoming: () => api.get("/predictions/upcoming"),
};
