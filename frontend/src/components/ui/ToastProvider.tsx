import React, { createContext, useCallback, useContext, useState } from "react";
import { AlertCircle, CheckCircle2, Trophy, X } from "lucide-react";

type ToastTone = "success" | "error" | "record";

interface ToastItem {
  id: number;
  message: string;
  tone: ToastTone;
}

interface ToastContextValue {
  notify: (message: string, tone?: ToastTone) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([]);

  const notify = useCallback((message: string, tone: ToastTone = "success") => {
    const id = Date.now() + Math.floor(Math.random() * 1000);
    setItems((prev) => [...prev, { id, message, tone }]);
    window.setTimeout(() => {
      setItems((prev) => prev.filter((item) => item.id !== id));
    }, tone === "record" ? 6000 : 3800);
  }, []);

  return (
    <ToastContext.Provider value={{ notify }}>
      {children}
      <div
        aria-live="polite"
        className="fixed bottom-28 left-4 right-4 z-[65] flex flex-col items-center gap-2 pointer-events-none safe-bottom lg:bottom-6 lg:left-auto lg:right-6 lg:items-end"
      >
        {items.map((item) => (
          <div
            key={item.id}
            className={`pointer-events-auto ${item.tone === "record" ? "record-pop" : "animate-enter"} flex items-center gap-2.5 rounded-xl px-4 py-3 text-sm font-medium shadow-lg border max-w-md w-full lg:w-auto`}
            style={{
              backgroundColor: item.tone === "record" ? "#DF9E64" : "var(--bg-surface)",
              borderColor: item.tone === "error" ? "var(--danger)" : "var(--border-strong)",
              color: item.tone === "record" ? "#16110D" : "var(--text-primary)",
            }}
          >
            {item.tone === "error" ? (
              <AlertCircle className="w-4 h-4 shrink-0" style={{ color: "var(--danger)" }} />
            ) : item.tone === "record" ? (
              <Trophy className="w-5 h-5 shrink-0" />
            ) : (
              <CheckCircle2 className="w-4 h-4 shrink-0" style={{ color: "var(--accent-primary)" }} />
            )}
            <span className="flex-1">{item.message}</span>
            <button
              type="button"
              onClick={() => setItems((prev) => prev.filter((x) => x.id !== item.id))}
              aria-label="Close"
              className="p-1 rounded-md opacity-60 hover:opacity-100"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast(): ToastContextValue {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useToast must be used within ToastProvider");
  return ctx;
}
