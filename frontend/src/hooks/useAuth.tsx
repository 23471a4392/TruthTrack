import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiRequest, getStoredToken, setStoredToken } from "../api/client";
import type { TokenResponse, User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  theme: "light" | "dark";
  toggleTheme: () => void;
  setThemeLocal: (t: "light" | "dark") => void;
  login: (emailOrUsername: string, password: string) => Promise<User>;
  register: (payload: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    organization?: string;
  }) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    const saved = localStorage.getItem("truthtrack_theme");
    return saved === "dark" ? "dark" : "light";
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
    localStorage.setItem("truthtrack_theme", theme);
  }, [theme]);

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiRequest<User>("/auth/me");
      setUser(me);
      if (me.settings?.theme === "dark" || me.settings?.theme === "light") {
        setTheme(me.settings.theme);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = async (emailOrUsername: string, password: string): Promise<User> => {
    const res = await apiRequest<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email_or_username: emailOrUsername, password }),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    if (res.user.settings?.theme === "dark" || res.user.settings?.theme === "light") {
      setTheme(res.user.settings.theme);
    }
    return res.user;
  };

  const register = async (payload: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    organization?: string;
  }): Promise<User> => {
    const res = await apiRequest<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const logout = async () => {
    try {
      if (getStoredToken()) {
        await apiRequest("/auth/logout", { method: "POST" });
      }
    } catch {
      // clear local session regardless
    } finally {
      setStoredToken(null);
      setUser(null);
    }
  };

  const toggleTheme = () => {
    const next = theme === "light" ? "dark" : "light";
    setTheme(next);
    if (user && getStoredToken()) {
      void apiRequest<User>("/auth/settings", {
        method: "PUT",
        body: JSON.stringify({ theme: next }),
      })
        .then(setUser)
        .catch(() => {});
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        theme,
        toggleTheme,
        setThemeLocal: setTheme,
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
