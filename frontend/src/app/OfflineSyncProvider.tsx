import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { RefreshCw, WifiOff } from "lucide-react";
import { api } from "@/lib/api";
import {
  enqueueExtraction,
  listQueuedExtractions,
  removeQueuedExtraction,
  updateQueuedExtractionError,
  type QueuedExtraction,
} from "@/lib/offlineDb";
import { useI18n } from "@/i18n";

interface OfflineSyncContextValue {
  online: boolean;
  pending: QueuedExtraction[];
  syncing: boolean;
  queueExtraction: (payload: Record<string, unknown>) => Promise<void>;
  syncNow: () => Promise<void>;
}

const OfflineSyncContext = createContext<OfflineSyncContextValue | null>(null);

export function OfflineSyncProvider({ children }: { children: React.ReactNode }) {
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const queryClient = useQueryClient();

  const [online, setOnline] = useState<boolean>(
    typeof navigator !== "undefined" ? navigator.onLine : true
  );
  const [pending, setPending] = useState<QueuedExtraction[]>([]);
  const [syncing, setSyncing] = useState(false);

  const reloadPending = useCallback(async () => {
    const items = await listQueuedExtractions();
    setPending(items);
  }, []);

  const syncNow = useCallback(async () => {
    if (typeof navigator !== "undefined" && !navigator.onLine) return;
    setSyncing(true);
    try {
      const items = await listQueuedExtractions();
      for (const item of items) {
        try {
          await api.createExtraction(item.payload);
          await removeQueuedExtraction(item.clientId);
        } catch (err) {
          await updateQueuedExtractionError(
            item.clientId,
            err instanceof Error ? err.message : "Sync failed"
          );
        }
      }
      await reloadPending();
      if (items.length > 0) {
        void queryClient.invalidateQueries({ queryKey: ["extractions"] });
        void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
        void queryClient.invalidateQueries({ queryKey: ["coffees"] });
      }
    } finally {
      setSyncing(false);
    }
  }, [queryClient, reloadPending]);

  const queueExtraction = useCallback(
    async (payload: Record<string, unknown>) => {
      await enqueueExtraction(payload);
      await reloadPending();
    },
    [reloadPending]
  );

  useEffect(() => {
    void reloadPending();
    const onOnline = () => {
      setOnline(true);
      void syncNow();
    };
    const onOffline = () => setOnline(false);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, [reloadPending, syncNow]);

  return (
    <OfflineSyncContext.Provider value={{ online, pending, syncing, queueExtraction, syncNow }}>
      {(!online || pending.length > 0) && (
        <div
          role="status"
          className="sticky top-0 z-50 px-4 py-2 text-xs font-medium flex items-center justify-center gap-3 border-b"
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
          {pending.length > 0 && (
            <span className="font-telemetry">
              {isFr
                ? `${pending.length} extraction(s) non synchronisée(s)`
                : `${pending.length} unsynced extraction(s)`}
            </span>
          )}
          {online && pending.length > 0 && (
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
