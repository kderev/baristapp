import { useDialogFocus } from "@/components/ui/Primitives";
import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  BarChart3,
  Bell,
  BookMarked,
  BookOpen,
  Coffee,
  Compass,
  Globe,
  GraduationCap,
  Menu,
  Plus,
  Settings,
  ShieldCheck,
  Sliders,
  Sparkles,
  Sun,
  Wallet,
  Wrench,
  X,
} from "lucide-react";
import { useAuth } from "@/app/AuthProvider";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { CURRENT_RELEASE_VERSION } from "@/data/releases";

const WhatsNewModal = lazy(() =>
  import("@/components/whatsnew/WhatsNewModal").then((m) => ({ default: m.WhatsNewModal }))
);

function seenReleaseStorageKey(userId: string): string {
  return `baristapp_seen_release_${userId}`;
}

export function AppShell() {
  const { session, applySession } = useAuth();
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const location = useLocation();
  const [whatsNewOpen, setWhatsNewOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "instant" as ScrollBehavior });
    setMobileMenuOpen(false);
  }, [location.pathname]);

  const drawerRef = useDialogFocus(mobileMenuOpen, () => setMobileMenuOpen(false));

  useEffect(() => {
    if (!session?.onboarding_completed) return;
    if (session.last_seen_release === CURRENT_RELEASE_VERSION) return;
    try {
      if (
        window.localStorage.getItem(seenReleaseStorageKey(session.user.id)) ===
        CURRENT_RELEASE_VERSION
      ) {
        return;
      }
    } catch {
      // Ignore storage access errors in private browsing modes.
    }
    setWhatsNewOpen(true);
  }, [session?.user.id, session?.onboarding_completed, session?.last_seen_release]);

  const handleCloseWhatsNew = useCallback(() => {
    setWhatsNewOpen(false);
    if (session) {
      try {
        window.localStorage.setItem(seenReleaseStorageKey(session.user.id), CURRENT_RELEASE_VERSION);
      } catch {
        // Ignore storage write errors.
      }
    }
    if (session && session.last_seen_release !== CURRENT_RELEASE_VERSION) {
      applySession({ ...session, last_seen_release: CURRENT_RELEASE_VERSION });
      void api.updateProfile({ last_seen_release: CURRENT_RELEASE_VERSION }).catch(() => undefined);
    }
  }, [session, applySession]);

  const navGroups = [
    {
      label: isFr ? "Au quotidien" : "Daily",
      items: [
        { to: "/", label: t("nav.today"), icon: Sun, end: true },
        { to: "/dial-in", label: t("dialIn.title"), icon: Sliders },
        { to: "/coach", label: t("coach.title"), icon: Sparkles },
      ],
    },
    {
      label: isFr ? "Mon café" : "My coffee",
      items: [
        { to: "/coffees", label: t("nav.coffees"), icon: Coffee },
        { to: "/history", label: t("nav.history"), icon: BookOpen },
        { to: "/recipes", label: isFr ? "Recettes" : "Recipes", icon: BookMarked },
        { to: "/equipment", label: t("nav.equipment"), icon: Wrench },
      ],
    },
    {
      label: isFr ? "Explorer" : "Explore",
      items: [
        { to: "/budget", label: "Budget", icon: Wallet },
        { to: "/passport", label: isFr ? "Passeport" : "Passport", icon: Globe },
        { to: "/academy", label: "Academy", icon: GraduationCap },
        { to: "/stats", label: isFr ? "Statistiques" : "Statistics", icon: BarChart3 },
        { to: "/discovery", label: isFr ? "Découverte" : "Discovery", icon: Compass },
        { to: "/maintenance", label: isFr ? "Entretien" : "Maintenance", icon: ShieldCheck },
      ],
    },
  ];

  const utilityLinks = [
    { to: "/integrations", label: isFr ? "Intégrations" : "Integrations", icon: Bell },
    { to: "/settings", label: t("nav.settings"), icon: Settings },
  ];

  // Mobile 5-entry bar: Today | Coffees | Brew (featured) | Budget | Profile
  const mobileLinks = [
    { to: "/", label: t("nav.today"), icon: Sun, end: true },
    { to: "/coffees", label: t("nav.coffees"), icon: Coffee },
    { to: "/extract", label: t("nav.newExtraction"), icon: Plus, featured: true },
    { to: "/budget", label: "Budget", icon: Wallet },
    { to: "/settings", label: t("nav.profile"), icon: Settings },
  ];

  return (
    <div className="min-h-dvh flex flex-col lg:flex-row">
      {/* Desktop Sidebar */}
      <aside
        className="hidden lg:flex lg:flex-col lg:w-64 lg:fixed lg:inset-y-0 surface-bar px-4 py-6 justify-between overflow-y-auto"
      >
        <div className="flex flex-col gap-5">
          {/* Brand Wordmark */}
          <div className="flex items-center gap-3 px-2">
            <img src="/icons/icon.svg" alt="BaristApp" className="w-9 h-9 rounded-xl shadow-xs" />
            <div>
              <div className="font-editorial text-xl font-semibold leading-none tracking-[-0.03em]">
                BaristApp
              </div>
              <div className="text-xs mt-1" style={{ color: "rgba(247, 242, 234, 0.62)" }}>
                {t("app.slogan")}
              </div>
            </div>
          </div>

          {/* Primary Brew Trigger */}
          <NavLink
            to="/extract"
            className="flex items-center justify-center gap-2 rounded-full px-4 min-h-11 text-sm font-semibold active:scale-[0.98] hover:opacity-90"
            style={{
              backgroundColor: "#DF9E64",
              color: "#16110D",
            }}
          >
            <Plus className="w-4 h-4 stroke-[2.2]" />
            <span>{t("extractions.newTitle")}</span>
          </NavLink>

          {/* Grouped Editorial Navigation */}
          <nav aria-label="Main navigation" className="flex flex-col gap-4">
            {navGroups.map((group) => (
              <div key={group.label} className="flex flex-col gap-0.5">
                <div className="eyebrow px-3 mb-1 text-xs !text-[#F7F2EA]/55">{group.label}</div>
                {group.items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.end}
                      className={({ isActive }) =>
                        `group flex items-center gap-3 px-3 py-1.5 rounded-xl text-sm ${
                          isActive ? "font-semibold" : "font-medium hover:bg-white/8"
                        }`
                      }
                      style={({ isActive }) =>
                        isActive
                          ? {
                              backgroundColor: "rgba(255, 244, 230, 0.12)",
                              color: "#FFFAF3",
                            }
                          : { color: "rgba(247, 242, 234, 0.78)" }
                      }
                    >
                      {({ isActive }) => (
                        <>
                          <Icon
                            className="w-4 h-4 shrink-0"
                            style={{ color: isActive ? "#DF9E64" : "rgba(247, 242, 234, 0.55)" }}
                          />
                          <span className="truncate">{item.label}</span>
                        </>
                      )}
                    </NavLink>
                  );
                })}
              </div>
            ))}
          </nav>
        </div>

        {/* Quiet Footer Utilities & Colophon */}
        <div className="pt-4 mt-4 border-t flex flex-col gap-1" style={{ borderColor: "rgba(255, 244, 230, 0.12)" }}>
          {utilityLinks.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-1.5 rounded-xl text-sm ${
                    isActive ? "font-semibold" : "font-medium hover:bg-white/8"
                  }`
                }
                style={({ isActive }) =>
                  isActive
                    ? {
                        backgroundColor: "rgba(255, 244, 230, 0.12)",
                        color: "#FFFAF3",
                      }
                    : { color: "rgba(247, 242, 234, 0.78)" }
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
          <div className="px-3 pt-2.5 flex items-center justify-between text-xs" style={{ color: "rgba(247, 242, 234, 0.62)" }}>
            <button
              type="button"
              onClick={() => setWhatsNewOpen(true)}
              className="inline-flex items-center gap-1.5 font-medium hover:text-[#DF9E64] cursor-pointer transition-colors"
              title={isFr ? "Voir les nouveautés" : "View release notes"}
            >
              <span>BaristApp v{CURRENT_RELEASE_VERSION}</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Compact Top Header — 1-tap access to full navigation drawer from any screen */}
      <header
        className="lg:hidden sticky top-0 z-30 safe-top backdrop-blur-xl"
        style={{
          backgroundColor: "color-mix(in srgb, var(--bg-canvas) 82%, transparent)",
        }}
      >
        <div className="max-w-4xl mx-auto px-4 h-12 flex items-center justify-between gap-3">
          <NavLink to="/" className="flex items-center gap-2.5 min-w-0">
            <img src="/icons/icon.svg" alt="BaristApp" className="w-7 h-7 rounded-lg shrink-0" />
            <span className="font-editorial text-lg font-semibold leading-none tracking-[-0.025em] truncate">
              BaristApp
            </span>
          </NavLink>
          <button
            type="button"
            onClick={() => setMobileMenuOpen(true)}
            aria-label={isFr ? "Ouvrir le menu" : "Open menu"}
            className="inline-flex items-center gap-1.5 min-h-9 px-3 rounded-full text-xs font-medium border cursor-pointer"
            style={{
              backgroundColor: "var(--bg-surface)",
              borderColor: "var(--border-subtle)",
              color: "var(--text-primary)",
            }}
          >
            <Menu className="w-4 h-4" />
            <span>{isFr ? "Menu" : "Menu"}</span>
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 lg:pl-64 pb-32 lg:pb-14">
        <div className="animate-enter max-w-5xl mx-auto px-4 sm:px-6 lg:px-10 pt-5 sm:pt-8 lg:pt-9" key={location.pathname}>
          <Outlet />
        </div>
      </main>

      {/* Mobile Bottom Navigation Bar — floating espresso dock */}
      <nav
        aria-label="Mobile navigation"
        className="lg:hidden fixed inset-x-3 z-40 mx-auto max-w-md rounded-[1.75rem] surface-bar border border-white/10"
        style={{
          bottom: "max(0.75rem, calc(env(safe-area-inset-bottom, 0px) - 0.25rem))",
          boxShadow: "0 18px 40px -12px rgba(20, 12, 8, 0.55)",
        }}
      >
        <div className="grid grid-cols-5 items-center px-2 py-1.5">
          {mobileLinks.map((item) => {
            const Icon = item.icon;
            if (item.featured) {
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className="flex flex-col items-center justify-center gap-1 -mt-7"
                >
                  <span
                    className="w-14 h-14 rounded-full grid place-items-center active:scale-90 ring-4 ring-[var(--bg-canvas)]"
                    style={{
                      backgroundColor: "#DF9E64",
                      color: "#16110D",
                    }}
                  >
                    <Icon className="w-6 h-6 stroke-[2.4]" />
                  </span>
                  <span className="text-[11px] font-semibold" style={{ color: "#F0BE8C" }}>
                    {item.label}
                  </span>
                </NavLink>
              );
            }
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className="flex flex-col items-center justify-center gap-1 min-h-11 py-1 rounded-xl"
                style={({ isActive }) => ({
                  color: isActive ? "#F0BE8C" : "rgba(247, 242, 234, 0.7)",
                })}
              >
                {({ isActive }) => (
                  <>
                    <span
                      className="px-3 py-1 rounded-full grid place-items-center"
                      style={{
                        backgroundColor: isActive ? "rgba(223, 158, 100, 0.2)" : "transparent",
                      }}
                    >
                      <Icon className="w-[18px] h-[18px]" />
                    </span>
                    <span className={`text-[11px] truncate max-w-full ${isActive ? "font-semibold" : "font-medium"}`}>
                      {item.label}
                    </span>
                  </>
                )}
              </NavLink>
            );
          })}
        </div>
      </nav>

      {/* Mobile Full Navigation Drawer Sheet */}
      {mobileMenuOpen &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            ref={drawerRef}
            tabIndex={-1}
            role="dialog"
            aria-modal="true"
            aria-label={isFr ? "Navigation complète" : "Full navigation"}
            className="lg:hidden fixed inset-0 z-[60] flex items-end justify-center backdrop-blur-xs"
            style={{ backgroundColor: "rgba(18, 13, 10, 0.56)" }}
            onClick={() => setMobileMenuOpen(false)}
          >
            <div
              className="animate-enter w-full max-h-[85dvh] overflow-y-auto overscroll-contain rounded-t-3xl p-5 safe-bottom border-t"
              style={{
                backgroundColor: "var(--bg-surface)",
                borderColor: "var(--border-subtle)",
                boxShadow: "var(--shadow-md)",
              }}
              onClick={(e) => e.stopPropagation()}
            >
              <div
                className="flex items-center justify-between pb-3.5 mb-4 border-b"
                style={{ borderColor: "var(--border-subtle)" }}
              >
                <div className="flex items-center gap-2.5">
                  <img src="/icons/icon.svg" alt="BaristApp" className="w-7 h-7 rounded-lg" />
                  <span className="font-editorial text-xl font-semibold">BaristApp</span>
                </div>
                <button
                  type="button"
                  onClick={() => setMobileMenuOpen(false)}
                  aria-label={t("app.close")}
                  className="min-h-9 min-w-9 grid place-items-center rounded-full hover:bg-[var(--bg-subtle)] cursor-pointer"
                  style={{ color: "var(--text-secondary)" }}
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="flex flex-col gap-5">
                {navGroups.map((group) => (
                  <div key={group.label} className="flex flex-col gap-2">
                    <div className="eyebrow px-1">{group.label}</div>
                    <div className="grid grid-cols-2 gap-2">
                      {group.items.map((item) => {
                        const Icon = item.icon;
                        return (
                          <NavLink
                            key={item.to}
                            to={item.to}
                            end={item.end}
                            onClick={() => setMobileMenuOpen(false)}
                            className="flex items-center gap-2.5 px-3.5 min-h-12 rounded-xl text-sm font-medium border"
                            style={({ isActive }) =>
                              isActive
                                ? {
                                    backgroundColor: "var(--accent-warm-soft)",
                                    borderColor: "var(--accent-warm)",
                                    color: "var(--accent-warm)",
                                  }
                                : {
                                    backgroundColor: "var(--bg-canvas)",
                                    borderColor: "var(--border-subtle)",
                                    color: "var(--text-primary)",
                                  }
                            }
                          >
                            <Icon className="w-4 h-4 shrink-0" />
                            <span className="truncate">{item.label}</span>
                          </NavLink>
                        );
                      })}
                    </div>
                  </div>
                ))}

                <div
                  className="pt-3 border-t flex flex-wrap items-center justify-between gap-2"
                  style={{ borderColor: "var(--border-subtle)" }}
                >
                  <div className="flex flex-wrap gap-2">
                    {utilityLinks.map((item) => {
                      const Icon = item.icon;
                      return (
                        <NavLink
                          key={item.to}
                          to={item.to}
                          onClick={() => setMobileMenuOpen(false)}
                          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-medium border"
                          style={{
                            backgroundColor: "var(--bg-canvas)",
                            borderColor: "var(--border-subtle)",
                            color: "var(--text-secondary)",
                          }}
                        >
                          <Icon className="w-3.5 h-3.5" />
                          <span>{item.label}</span>
                        </NavLink>
                      );
                    })}
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setMobileMenuOpen(false);
                      setWhatsNewOpen(true);
                    }}
                    className="text-xs font-telemetry font-medium px-2.5 py-1.5 rounded-full cursor-pointer"
                    style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
                  >
                    v{CURRENT_RELEASE_VERSION}
                  </button>
                </div>
              </div>
            </div>
          </div>,
          document.body
        )}

      {whatsNewOpen && (
        <Suspense fallback={null}>
          <WhatsNewModal open={whatsNewOpen} onClose={handleCloseWhatsNew} />
        </Suspense>
      )}
    </div>
  );
}
