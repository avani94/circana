import React, { createContext, useContext, useState, useEffect } from "react";
import * as SecureStore from "expo-secure-store";
import { authApi, saveToken, clearToken } from "../api/client";

type AuthContextValue = {
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    SecureStore.getItemAsync("circana_token").then((token) => {
      setIsAuthenticated(!!token);
      setLoading(false);
    });
  }, []);

  async function login(email: string, password: string) {
    const { data } = await authApi.login(email, password);
    await saveToken(data.access_token);
    setIsAuthenticated(true);
  }

  async function signup(email: string, password: string) {
    const { data } = await authApi.signup(email, password);
    await saveToken(data.access_token);
    setIsAuthenticated(true);
  }

  async function logout() {
    await clearToken();
    setIsAuthenticated(false);
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
