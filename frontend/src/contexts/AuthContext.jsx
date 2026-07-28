import React, { createContext, useCallback, useContext, useMemo, useState } from "react";
import { api, formatApiError } from "@/lib/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");

  const bootstrap = useCallback(async () => {
    try {
      const r = await api.get("/auth/me");
      setUser(r.data);
    } catch (e) {
      if (e.response?.status !== 401) {
        console.error("Auth bootstrap failed:", e.message);
      }
      setUser(false);
    }
  }, []);

  const login = useCallback(async (email, password) => {
    try {
      setError("");
      const { data } = await api.post("/auth/login", { email, password });
      setUser(data.user);
      return data.user;
    } catch (e) {
      const msg = formatApiError(e.response?.data?.detail) || e.message;
      setError(msg);
      throw new Error(msg);
    }
  }, []);

  const logout = useCallback(async () => {
    try { await api.post("/auth/logout"); } catch (e) { console.error("Logout call failed:", e.message); }
    setUser(false);
  }, []);

  const refreshMe = useCallback(async () => {
    try {
      const r = await api.get("/auth/me");
      setUser(r.data);
      return r.data;
    } catch (e) {
      console.error("refreshMe failed:", e.message);
      setUser(false);
    }
  }, []);

  const value = useMemo(
    () => ({ user, login, logout, refreshMe, error, setError, bootstrap }),
    [user, login, logout, refreshMe, error, bootstrap]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
