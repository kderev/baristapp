import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { RefreshCw, Trash2, WifiOff } from "lucide-react";
import { api } from "@/lib/api";
import {
  enqueueExtraction,
  listQueuedExtractions,
  removeQueuedExtraction,
  updateQueuedExtractionError,
  type QueuedExtraction,
} from "@/lib/offlineDb";
import { useAuth } from "@/app/AuthProvider";
import { countLabel } from "@/lib/plural";
import { useI18n } from "@/i18n";

interface OfflineSyncContextValue {
  online: boolean;
  pending: QueuedExtraction[];
  syncing: boolean;
  queueExtraction: (payload: Record<string, unknown>) => Promise<void>;
  discardQueuedExtraction: (clientId: string) => Promise<void>;
  syncNow: () => Promise<void>;
}

const OfflineSyncContext = createContext<OfflineSyncContextValue | null>(null);

export function OfflineSyncProvider({ children }: { children: React.ReactNode }) {
  const { session, offlineUserId, refreshAuth } = useAuth();
  const userId = session?.user.id ?? offlineUserId;
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const queryClient = useQueryClient();

  const [connected, setOnline] = useState<boolean>(
    typeof navigator !== "undefined" ? navigator.onLine : true
  );
  const online = connected && !offlineUserId;
  const [pending, setPending] = useState<QueuedExtraction[]>([]);
  const [syncing, setSyncing] = useState(false);
  const syncingRef = useRef(false);
  const activeUser = useRef(userId);
  activeUser.current = userId;

  const reloadPending = useCallback(async () => {
    if (!userId) {
      setPending([]);
      return;
    }
    const items = await listQueuedExtractions(userId);
    if (activeUser.current === userId) setPending(items);
  }, [userId]);

  const syncNow = useCallback(async () => {
    if (!userId || !session) return;
    if (typeof navigator !== "undefined" && !navigator.onLine) return;
    if (syncingRef.current) return;
    syncingRef.current = true;
    setSyncing(true);
    try {
      const items = await listQueuedExtractions(userId);
      let syncedAny = false;
      for (const item of items) {
        if (activeUser.current !== userId) break;
        try {
          await api.createExtraction({
            ...item.payload,
            extracted_at: item.payload.extracted_at ?? item.createdAt,
            client_id: item.clientId,
          });
          await removeQueuedExtraction(item.clientId);
          syncedAny = true;
        } catch (err) {
          await updateQueuedExtractionError(
            item.clientId,
            err instanceof Error ? err.message : "Sync failed"
          );
        }
      }
      await reloadPending();
      if (syncedAny) {
        // Shots affect stock, maintenance, recommendations, stats, budget, Passport and Academy.
        void queryClient.invalidateQueries();
      }
    } finally {
      syncingRef.current = false;
      setSyncing(false);
    }
  }, [queryClient, reloadPending, userId, session]);

  const queueExtraction = useCallback(
    async (payload: Record<string, unknown>) => {
      if (!userId) return;
      await enqueueExtraction(payload, undefined, userId);
      await reloadPending();
    },
    [reloadPending, userId]
  );

  const discardQueuedExtraction = useCallback(
    async (clientId: string) => {
      await removeQueuedExtraction(clientId);
      await reloadPending();
    },
    [reloadPending]
  );

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      if (!userId) {
        setPending([]);
        return;
      }
      const items = await listQueuedExtractions(userId);
      if (cancelled) return;
      setPending(items);
      if (items.length > 0 && (typeof navigator === "undefined" || navigator.onLine)) {
        void syncNow();
      }
    })();

    const onOnline = () => {
      setOnline(true);
      void syncNow();
    };
    const onOffline = () => setOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      cancelled = true;
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, [syncNow, userId]);

  const userPending = pending.filter(item => item.userId === userId);
  const firstFailed = userPending.find((item) => Boolean(item.lastError));

  return (
    <OfflineSyncContext.Provider
      value={{ online, pending: userPending, syncing, queueExtraction, discardQueuedExtraction, syncNow }}
    >
      {Boolean(userId) && (!online || userPending.length > 0) && (
        <div
          role="status"
          className="sticky top-0 z-50 px-4 py-2 text-xs font-medium flex flex-wrap items-center justify-center gap-3 border-b"
          style={{
            backgroundColor: online ? "var(--accent-warm-soft)" : "var(--bg-subtle)",
            borderColor: "var(--border-strong)",
            color: "var(--text-primary)",
          }}
        >
          {!online && (
            <span className="inline-flex items-center gap-1.5">
              <WifiOff className="w-3.5 h-3.5" />
              {isFr
                ? "Mode hors connexion : le chronomètre et l'enregistrement local restent actifs."
                : "Offline mode: stopwatch and local extraction queuing remain available."}
            </span>
          )}
          {userPending.length > 0 && (
            <span className="font-telemetry">
              {isFr
                ? countLabel(true, userPending.length, ["extraction non synchronisée", "extractions non synchronisées"], ["", ""])
                : countLabel(false, userPending.length, ["", ""], ["unsynced extraction", "unsynced extractions"])}
            </span>
          )}
          {firstFailed?.lastError && (
            <span style={{ color: "var(--danger)" }}>
              ({firstFailed.lastError})
            </span>
          )}
          {offlineUserId && connected && (
            <button type="button" className="underline" onClick={() => void refreshAuth()}>
              {isFr ? "Réessayer la connexion" : "Retry connection"}
            </button>
          )}
          {online && userPending.length > 0 && (
            <button
              type="button"
              onClick={() => void syncNow()}
              disabled={syncing}
              className="inline-flex items-center gap-1 underline cursor-pointer"
              style={{ color: "var(--accent-primary)" }}
            >
              <RefreshCw className={`w-3.5 h-3.5 ${syncing ? "animate-spin" : ""}`} />
              {isFr ? "Synchroniser" : "Sync now"}
            </button>
          )}
          {firstFailed && (
            <button
              type="button"
              onClick={() => void discardQueuedExtraction(firstFailed.clientId)}
              className="inline-flex items-center gap-1 underline cursor-pointer"
              style={{ color: "var(--danger)" }}
            >
              <Trash2 className="w-3.5 h-3.5" />
              {isFr ? "Ignorer l'échec" : "Discard failed"}
            </button>
          )}
        </div>
      )}
      {children}
    </OfflineSyncContext.Provider>
  );
}

export function useOfflineSync(): OfflineSyncContextValue {
  const ctx = useContext(OfflineSyncContext);
  if (!ctx) throw new Error("useOfflineSync must be used within OfflineSyncProvider");
  return ctx;
}
