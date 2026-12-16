import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { api, ApiError, setCsrfToken, setUnauthorizedHandler } from "@/lib/api";
import type { AuthSession, AuthStatus } from "@/lib/types";
import { useI18n } from "@/i18n";
import { useTheme } from "./ThemeProvider";

// This identifier only partitions the local queue. It never authenticates API requests.
const offlineKey = "baristapp_offline_user";
function rememberUser(id: string | null) {
  try {
    if (id) localStorage.setItem(offlineKey, id);
    else localStorage.removeItem(offlineKey);
  } catch {
    // Private browsing may disable persistent storage.
  }
}

function rememberedUser() {
  try { return localStorage.getItem(offlineKey); } catch { return null; }
}

interface AuthContextValue {
  offlineUserId: string | null;
  status: AuthStatus | null;
  session: AuthSession | null;
  loading: boolean;
  connectionError: boolean;
  sessionExpired: boolean;
  refreshAuth: () => Promise<void>;
  applySession: (next: AuthSession) => void;
  setHasPasskeys: (hasPasskeys: boolean) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [offlineUserId, setOfflineUserId] = useState<string | null>(null);
  const [status, setStatus] = useState<AuthStatus | null>(null);
  const [session, setSession] = useState<AuthSession | null>(null);
  const [loading, setLoading] = useState(true);
  const [connectionError, setConnectionError] = useState(false);
  const [sessionExpired, setSessionExpired] = useState(false);
  const queryClient = useQueryClient();
  const { setLocale } = useI18n();
  const { setTheme } = useTheme();
  const hadSessionRef = useRef(false);

  const applySession = useCallback(
    (next: AuthSession) => {
      rememberUser(next.user.id);
      setOfflineUserId(null);
      hadSessionRef.current = true;
      setConnectionError(false);
      setSessionExpired(false);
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
    setConnectionError(false);
    try {
      if (!navigator.onLine) throw new TypeError("Offline");
      const authStatus = await api.getAuthStatus();
      setStatus(authStatus);
      if (authStatus.authenticated) {
        const me = await api.getMe();
        applySession(me);
      } else {
        rememberUser(null);
        setOfflineUserId(null);
        hadSessionRef.current = false;
        setCsrfToken(null);
        setSession(null);
        queryClient.clear();
      }
    } catch (error) {
      if (error instanceof ApiError && [401, 403].includes(error.status)) {
        rememberUser(null);
        queryClient.clear();
      }
      const networkFailure = !(error instanceof ApiError) || error.status >= 500;
      setOfflineUserId(networkFailure ? rememberedUser() : null);
      setConnectionError(true);
      setCsrfToken(null);
      setSession(null);
    } finally {
      setLoading(false);
    }
  }, [applySession, queryClient]);

  useEffect(() => {
    void refreshAuth();
  }, [refreshAuth]);

  useEffect(() => {
    if (!offlineUserId) return;
    const reconnect = () => { void refreshAuth(); };
    window.addEventListener("online", reconnect);
    return () => window.removeEventListener("online", reconnect);
  }, [offlineUserId, refreshAuth]);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      if (!hadSessionRef.current) return;
      rememberUser(null);
      setOfflineUserId(null);
      hadSessionRef.current = false;
      setCsrfToken(null);
      setSession(null);
      setSessionExpired(true);
      queryClient.clear();
      setStatus((prev) => (prev ? { ...prev, authenticated: false } : prev));
    });
    return () => setUnauthorizedHandler(null);
  }, [queryClient]);

  const logout = useCallback(async () => {
    hadSessionRef.current = false;
    rememberUser(null);
    setOfflineUserId(null);
    try {
      await api.logout();
    } finally {
      setCsrfToken(null);
      setSession(null);
      setSessionExpired(false);
      queryClient.clear();
      setStatus((prev) => (prev ? { ...prev, authenticated: false } : prev));
    }
  }, [queryClient]);

  return (
    <AuthContext.Provider
      value={{
        status,
        session,
        loading,
        offlineUserId,
        connectionError,
        sessionExpired,
        refreshAuth,
        applySession,
        setHasPasskeys,
        logout,
      }}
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
