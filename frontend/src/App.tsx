import { ComponentType, Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { I18nProvider, useI18n } from "@/i18n";
import { ThemeProvider } from "@/app/ThemeProvider";
import { AuthProvider, useAuth } from "@/app/AuthProvider";
import { OfflineSyncProvider } from "@/app/OfflineSyncProvider";
import { ToastProvider } from "@/components/ui/ToastProvider";
import { ErrorBoundary } from "@/components/ui/ErrorBoundary";
import { AppShell } from "@/components/layout/AppShell";
import { Skeleton } from "@/components/ui/Primitives";
import { AuthPage } from "@/features/auth/AuthPage";
import { OnboardingPage } from "@/features/onboarding/OnboardingPage";
import { TodayPage } from "@/features/today/TodayPage";
import { CoffeesPage } from "@/features/coffees/CoffeesPage";
import { CoffeeDetailPage } from "@/features/coffees/CoffeeDetailPage";
import { EquipmentPage } from "@/features/equipment/EquipmentPage";
import { NewExtractionPage } from "@/features/extractions/NewExtractionPage";
import { ExtractionsHistoryPage } from "@/features/extractions/ExtractionsHistoryPage";
import { SettingsPage } from "@/features/settings/SettingsPage";
import { DialInPage } from "@/features/dialin/DialInPage";
import { DialInSessionPage } from "@/features/dialin/DialInSessionPage";
import { CoachPage } from "@/features/coach/CoachPage";
import { RecipesPage } from "@/features/recipes/RecipesPage";
import { AcademyPage } from "@/features/academy/AcademyPage";
import { MaintenancePage } from "@/features/maintenance/MaintenancePage";
import { DiscoveryPage } from "@/features/discovery/DiscoveryPage";
import { IntegrationsPage } from "@/features/integrations/IntegrationsPage";

/**
 * Reload once cleanly if a lazy-loaded Vite chunk fails to fetch after a server update.
 */
function lazyWithRetry<T extends ComponentType<any>>(
  factory: () => Promise<{ default: T }>,
  chunkKey: string
) {
  return lazy(async () => {
    const storageKey = `baristapp_chunk_reload_${chunkKey}`;
    try {
      const mod = await factory();
      try {
        window.sessionStorage.removeItem(storageKey);
      } catch {
        // ignore
      }
      return mod;
    } catch (err) {
      try {
        if (!window.sessionStorage.getItem(storageKey)) {
          window.sessionStorage.setItem(storageKey, "1");
          window.location.reload();
          return new Promise<{ default: T }>(() => {});
        }
      } catch {
        // ignore storage errors
      }
      throw err;
    }
  });
}

// Lazy-load Recharts-heavy StatsPage, BudgetPage, and PassportPage to keep initial mobile PWA bundle fast
const StatsPage = lazyWithRetry(
  () => import("@/features/stats/StatsPage").then((m) => ({ default: m.StatsPage })),
  "stats"
);
const BudgetPage = lazyWithRetry(
  () => import("@/features/budget/BudgetPage").then((m) => ({ default: m.BudgetPage })),
  "budget"
);
const PassportPage = lazyWithRetry(
  () => import("@/features/passport/PassportPage").then((m) => ({ default: m.PassportPage })),
  "passport"
);

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 15_000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function AppRoutes() {
  const { session, loading } = useAuth();
  const { t } = useI18n();

  if (loading) {
    return (
      <div className="min-h-dvh flex flex-col items-center justify-center gap-3">
        <img src="/icons/icon.svg" alt="BaristApp" className="w-12 h-12 rounded-2xl animate-pulse" />
        <span className="text-sm" style={{ color: "var(--text-muted)" }}>
          {t("app.loading")}
        </span>
      </div>
    );
  }

  if (!session) {
    return <AuthPage />;
  }

  return (
    <Suspense
      fallback={
        <div className="max-w-4xl mx-auto p-6">
          <Skeleton className="h-56 w-full" />
        </div>
      }
    >
      <Routes>
        <Route path="/onboarding" element={<OnboardingPage />} />
        {!session.onboarding_completed && (
          <Route path="/" element={<Navigate to="/onboarding" replace />} />
        )}
        <Route element={<AppShell />}>
          <Route path="/" element={<TodayPage />} />
          <Route path="/coffees" element={<CoffeesPage />} />
          <Route path="/coffees/:id" element={<CoffeeDetailPage />} />
          <Route path="/extract" element={<NewExtractionPage />} />
          <Route path="/dial-in" element={<DialInPage />} />
          <Route path="/dial-in/:id" element={<DialInSessionPage />} />
          <Route path="/coach" element={<CoachPage />} />
          <Route path="/history" element={<ExtractionsHistoryPage />} />
          <Route path="/equipment" element={<EquipmentPage />} />
          <Route path="/stats" element={<StatsPage />} />
          <Route path="/budget" element={<BudgetPage />} />
          <Route path="/passport" element={<PassportPage />} />
          <Route path="/recipes" element={<RecipesPage />} />
          <Route path="/academy" element={<AcademyPage />} />
          <Route path="/maintenance" element={<MaintenancePage />} />
          <Route path="/discovery" element={<DiscoveryPage />} />
          <Route path="/integrations" element={<IntegrationsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <ThemeProvider>
          <I18nProvider>
            <ToastProvider>
              <AuthProvider>
                <OfflineSyncProvider>
                  <BrowserRouter>
                    <AppRoutes />
                  </BrowserRouter>
                </OfflineSyncProvider>
              </AuthProvider>
            </ToastProvider>
          </I18nProvider>
        </ThemeProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  );
}
