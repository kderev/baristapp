import React from "react";
import { AlertTriangle, Home, RefreshCw } from "lucide-react";

interface ErrorBoundaryState {
  hasError: boolean;
  errorMessage: string | null;
}

export class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  ErrorBoundaryState
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, errorMessage: null };
  }

  static getDerivedStateFromError(error: unknown): ErrorBoundaryState {
    return {
      hasError: true,
      errorMessage: error instanceof Error ? error.message : String(error ?? ""),
    };
  }

  componentDidCatch(error: unknown) {
    // Log silently for debugging without breaking the fallback UI
    console.error("[BaristApp] Render error caught by ErrorBoundary:", error);
  }

  render() {
    if (!this.state.hasError) {
      return this.props.children;
    }

    const isEn =
      typeof navigator !== "undefined" &&
      typeof localStorage !== "undefined" &&
      localStorage.getItem("baristapp_locale") === "en";

    return (
      <div className="min-h-dvh flex items-center justify-center p-6 safe-top safe-bottom">
        <div
          className="surface-card rounded-3xl max-w-md w-full p-7 flex flex-col items-center text-center gap-4"
          role="alert"
        >
          <div
            className="w-12 h-12 rounded-full grid place-items-center"
            style={{ backgroundColor: "var(--danger-soft)", color: "var(--danger)" }}
          >
            <AlertTriangle className="w-6 h-6" />
          </div>
          <h1 className="font-editorial text-2xl font-medium">
            {isEn ? "Something went wrong" : "L'affichage a rencontré une erreur"}
          </h1>
          <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {isEn
              ? "Your data is safely stored on your server. Reload the app to restore the screen."
              : "Vos données sont en sécurité sur votre serveur. Rechargez l'application pour reprendre normalement."}
          </p>
          {this.state.errorMessage && (
            <p
              className="text-[11px] font-telemetry px-3 py-2 rounded-xl max-w-full break-words"
              style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-muted)" }}
            >
              {this.state.errorMessage}
            </p>
          )}
          <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2 w-full">
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="inline-flex items-center justify-center gap-2 min-h-11 px-5 rounded-full text-sm font-medium cursor-pointer"
              style={{
                backgroundColor: "var(--accent-primary)",
                color: "var(--accent-primary-fg)",
              }}
            >
              <RefreshCw className="w-4 h-4" />
              {isEn ? "Reload app" : "Recharger l'app"}
            </button>
            <button
              type="button"
              onClick={() => {
                this.setState({ hasError: false, errorMessage: null });
                window.location.assign("/");
              }}
              className="inline-flex items-center justify-center gap-2 min-h-11 px-5 rounded-full text-sm font-medium border cursor-pointer"
              style={{
                backgroundColor: "var(--bg-surface)",
                borderColor: "var(--border-strong)",
                color: "var(--text-primary)",
              }}
            >
              <Home className="w-4 h-4" />
              {isEn ? "Home" : "Accueil"}
            </button>
          </div>
        </div>
      </div>
    );
  }
}
