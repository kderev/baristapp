import { useEffect } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  BarChart3,
  Bell,
  BookMarked,
  BookOpen,
  Coffee,
  Compass,
  GraduationCap,
  Plus,
  Settings,
  ShieldCheck,
  Sliders,
  Sparkles,
  Sun,
  Wrench,
} from "lucide-react";
import { useI18n } from "@/i18n";

export function AppShell() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const location = useLocation();

  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "instant" as ScrollBehavior });
  }, [location.pathname]);

  const desktopLinks = [
    { to: "/", label: t("nav.today"), icon: Sun, end: true },
    { to: "/extract", label: t("extractions.newTitle"), icon: Plus },
    { to: "/dial-in", label: t("dialIn.title"), icon: Sliders },
    { to: "/coach", label: t("coach.title"), icon: Sparkles },
    { to: "/history", label: t("nav.history"), icon: BookOpen },
    { to: "/coffees", label: t("nav.coffees"), icon: Coffee },
    { to: "/equipment", label: t("nav.equipment"), icon: Wrench },
    { to: "/stats", label: isFr ? "Statistiques" : "Statistics", icon: BarChart3 },
    { to: "/recipes", label: isFr ? "Recettes" : "Recipes", icon: BookMarked },
    { to: "/academy", label: "Barista Academy", icon: GraduationCap },
    { to: "/discovery", label: isFr ? "Découverte" : "Discovery", icon: Compass },
    { to: "/maintenance", label: isFr ? "Entretien" : "Maintenance", icon: ShieldCheck },
    { to: "/integrations", label: isFr ? "Intégrations" : "Integrations", icon: Bell },
    { to: "/settings", label: t("nav.settings"), icon: Settings },
  ];

  // Mobile 5-entry bar: Today | Coffees | Brew (featured) | Coach | Profile
  const mobileLinks = [
    { to: "/", label: t("nav.today"), icon: Sun, end: true },
    { to: "/coffees", label: t("nav.coffees"), icon: Coffee },
    { to: "/extract", label: t("nav.newExtraction"), icon: Plus, featured: true },
    { to: "/coach", label: "Coach", icon: Sparkles },
    { to: "/settings", label: t("nav.profile"), icon: Settings },
  ];

  return (
    <div className="min-h-dvh flex flex-col lg:flex-row">
      {/* Desktop Sidebar */}
      <aside
        className="hidden lg:flex lg:flex-col lg:w-64 lg:fixed lg:inset-y-0 border-r px-4 py-6 justify-between"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
        }}
      >
        <div>
          <div className="flex items-center gap-3 px-2.5 pb-6 mb-4 border-b" style={{ borderColor: "var(--border-subtle)" }}>
            <img src="/icons/icon.svg" alt="BaristApp" className="w-10 h-10 rounded-xl shadow-sm" />
            <div>
              <div className="font-editorial text-lg font-semibold leading-tight">BaristApp</div>
              <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                {t("app.slogan")}
              </div>
            </div>
          </div>

          <nav aria-label="Main navigation" className="flex flex-col gap-1">
            {desktopLinks.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium ${
                      isActive ? "shadow-xs" : "hover:bg-[var(--bg-subtle)]"
                    }`
                  }
                  style={({ isActive }) =>
                    isActive
                      ? {
                          backgroundColor: "var(--accent-primary-soft)",
                          color: "var(--accent-primary)",
                        }
                      : { color: "var(--text-secondary)" }
                  }
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        <div
          className="rounded-xl p-3 text-xs border"
          style={{
            backgroundColor: "var(--bg-subtle)",
            borderColor: "var(--border-subtle)",
            color: "var(--text-muted)",
          }}
        >
          <div className="font-semibold" style={{ color: "var(--text-secondary)" }}>
            BaristApp v1.0.0
          </div>
          <div className="mt-0.5">{isFr ? "Auto-hébergé · 100 % local" : "Self-hosted · Local-first"}</div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 lg:pl-64 pb-24 lg:pb-10 safe-top">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 sm:pt-8 animate-enter" key={location.pathname}>
          <Outlet />
        </div>
      </main>

      {/* Mobile Bottom Navigation Bar (5 entries, iPhone safe-area aware) */}
      <nav
        aria-label="Mobile navigation"
        className="lg:hidden fixed bottom-0 inset-x-0 z-40 border-t safe-bottom backdrop-blur-md"
        style={{
          backgroundColor: "color-mix(in srgb, var(--bg-surface) 92%, transparent)",
          borderColor: "var(--border-subtle)",
        }}
      >
        <div className="grid grid-cols-5 items-center max-w-lg mx-auto px-1 pt-1.5 pb-1.5">
          {mobileLinks.map((item) => {
            const Icon = item.icon;
            if (item.featured) {
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className="flex flex-col items-center justify-center gap-0.5"
                >
                  <span
                    className="w-12 h-11 rounded-2xl grid place-items-center text-white shadow-sm"
                    style={{ backgroundColor: "var(--accent-primary)" }}
                  >
                    <Icon className="w-5 h-5" />
                  </span>
                  <span className="text-[10px] font-semibold" style={{ color: "var(--accent-primary)" }}>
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
                  color: isActive ? "var(--accent-primary)" : "var(--text-muted)",
                })}
              >
                <Icon className="w-5 h-5" />
                <span className="text-[10px] font-medium truncate max-w-full">{item.label}</span>
              </NavLink>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
