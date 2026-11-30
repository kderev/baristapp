import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { api, setCsrfToken } from "@/lib/api";
import type { AuthSession, AuthStatus } from "@/lib/types";
import { useI18n } from "@/i18n";
import { useTheme } from "./ThemeProvider";

interface AuthContextValue {
  status: AuthStatus | null;
  session: AuthSession | null;
  loading: boolean;
  refreshAuth: () => Promise<void>;
  applySession: (next: AuthSession) => void;
  setHasPasskeys: (hasPasskeys: boolean) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [status, setStatus] = useState<AuthStatus | null>(null);
  const [session, setSession] = useState<AuthSession | null>(null);
  const [loading, setLoading] = useState(true);
  const queryClient = useQueryClient();
  const { setLocale } = useI18n();
  const { setTheme } = useTheme();

  const applySession = useCallback(
    (next: AuthSession) => {
      setCsrfToken(next.csrf_token);
      setSession((prev) => {
        if (prev && prev.user.id !== next.user.id) {
          queryClient.clear();
        }
        return next;
      });
      setStatus((prev) => ({
        initialized: true,
        allow_registration: prev?.allow_registration ?? false,
        authenticated: true,
        has_passkeys: prev?.has_passkeys ?? false,
      }));
      if (next.locale === "fr" || next.locale === "en") setLocale(next.locale);
      if (next.theme === "light" || next.theme === "dark" || next.theme === "system") {
        setTheme(next.theme);
      }
    },
    [queryClient, setLocale, setTheme]
  );

  const setHasPasskeys = useCallback((hasPasskeys: boolean) => {
    setStatus((prev) => (prev ? { ...prev, has_passkeys: hasPasskeys } : prev));
  }, []);

  const refreshAuth = useCallback(async () => {
    setLoading(true);
    try {
      const authStatus = await api.getAuthStatus();
      setStatus(authStatus);
      if (authStatus.authenticated) {
        const me = await api.getMe();
        applySession(me);
      } else {
        setCsrfToken(null);
        setSession(null);
        queryClient.clear();
      }
    } catch {
      setCsrfToken(null);
      setSession(null);
    } finally {
      setLoading(false);
    }
  }, [applySession, queryClient]);

  useEffect(() => {
    void refreshAuth();
  }, [refreshAuth]);

  const logout = useCallback(async () => {
    try {
      await api.logout();
    } finally {
      setCsrfToken(null);
      setSession(null);
      queryClient.clear();
      setStatus((prev) => (prev ? { ...prev, authenticated: false } : prev));
    }
  }, [queryClient]);

  return (
    <AuthContext.Provider
      value={{ status, session, loading, refreshAuth, applySession, setHasPasskeys, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
