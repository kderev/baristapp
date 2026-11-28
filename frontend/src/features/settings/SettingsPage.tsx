import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { LogOut, Smartphone, Sparkles, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/app/AuthProvider";
import { useTheme } from "@/app/ThemeProvider";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { ExperienceLevel, LocaleCode, ThemeMode, TimerConvention } from "@/lib/types";
import { Button, Card, Field, Input, Select } from "@/components/ui/Primitives";

export function SettingsPage() {
  const { session, logout, refreshAuth } = useAuth();
  const { theme, setTheme } = useTheme();
  const { locale, setLocale, t } = useI18n();
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const { data: profile } = useQuery({
    queryKey: ["profile"],
    queryFn: api.getProfile,
  });

  const [displayName, setDisplayName] = useState("");
  const [experienceLevel, setExperienceLevel] = useState<ExperienceLevel>("amateur");
  const [defaultTimer, setDefaultTimer] = useState<TimerConvention>("pump_start");

  // Account deletion state
  const [deletePassword, setDeletePassword] = useState("");
  const [deleteConfirm, setDeleteConfirm] = useState("");
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (profile) {
      setDisplayName(profile.display_name ?? "");
      setExperienceLevel(profile.experience_level);
      setDefaultTimer(profile.default_timer_convention);
    }
  }, [profile]);

  const updateProfileMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateProfile(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["profile"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      notify(t("settings.savedToast"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleSaveProfile = (e: React.FormEvent) => {
    e.preventDefault();
    updateProfileMutation.mutate({
      display_name: displayName.trim() || null,
      experience_level: experienceLevel,
      default_timer_convention: defaultTimer,
      locale,
      theme,
    });
  };

  const handleLocaleChange = (next: LocaleCode) => {
    setLocale(next);
    updateProfileMutation.mutate({ locale: next });
  };

  const handleThemeChange = (next: ThemeMode) => {
    setTheme(next);
    updateProfileMutation.mutate({ theme: next });
  };

  const handleDeleteAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setDeleting(true);
    try {
      await api.deleteAccount({ password: deletePassword, confirm_text: deleteConfirm });
      await refreshAuth();
    } catch (err) {
      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <header className="flex items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">{t("settings.title")}</h1>
          {session && (
            <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
              {session.user.email}
            </p>
          )}
        </div>
        <Button variant="secondary" size="sm" onClick={() => void logout()}>
          <LogOut className="w-4 h-4" />
          {t("auth.signOut")}
        </Button>
      </header>

      {/* Profile settings */}
      <Card>
        <h2 className="font-editorial text-xl font-semibold mb-4">{t("settings.profileSection")}</h2>
        <form onSubmit={handleSaveProfile} className="flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Field label={t("auth.displayName")}>
              <Input value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
            </Field>
            <Field label={t("onboarding.levelLabel")}>
              <Select
                value={experienceLevel}
                onChange={(e) => setExperienceLevel(e.target.value as ExperienceLevel)}
              >
                <option value="beginner">{t("onboarding.levels.beginner")}</option>
                <option value="amateur">{t("onboarding.levels.amateur")}</option>
                <option value="enthusiast">{t("onboarding.levels.enthusiast")}</option>
                <option value="experienced">{t("onboarding.levels.experienced")}</option>
              </Select>
            </Field>
          </div>

          <Field label={t("settings.defaultTimer")}>
            <Select
              value={defaultTimer}
              onChange={(e) => setDefaultTimer(e.target.value as TimerConvention)}
            >
              <option value="pump_start">{t("timer.conventions.pump_start")}</option>
              <option value="first_drop">{t("timer.conventions.first_drop")}</option>
              <option value="preinfusion_end">{t("timer.conventions.preinfusion_end")}</option>
              <option value="custom">{t("timer.conventions.custom")}</option>
            </Select>
          </Field>

          <div className="flex justify-end">
            <Button type="submit" disabled={updateProfileMutation.isPending}>
              {updateProfileMutation.isPending ? t("app.saving") : t("app.save")}
            </Button>
          </div>
        </form>
      </Card>

      {/* Appearance & Language */}
      <Card className="flex flex-col gap-4">
        <h2 className="font-editorial text-xl font-semibold">{t("settings.appearanceSection")}</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Field label={t("settings.language")}>
            <div className="grid grid-cols-2 gap-2">
              {(["fr", "en"] as LocaleCode[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => handleLocaleChange(code)}
                  className="min-h-11 rounded-xl text-sm font-medium border cursor-pointer"
                  style={{
                    backgroundColor: locale === code ? "var(--accent-primary)" : "var(--bg-subtle)",
                    color: locale === code ? "#FFFFFF" : "var(--text-primary)",
                    borderColor: locale === code ? "var(--accent-primary)" : "var(--border-subtle)",
                  }}
                >
                  {code === "fr" ? "Français" : "English"}
                </button>
              ))}
            </div>
          </Field>

          <Field label={t("settings.theme")}>
            <div className="grid grid-cols-3 gap-2">
              {(["light", "dark", "system"] as ThemeMode[]).map((mode) => (
                <button
                  key={mode}
                  type="button"
                  onClick={() => handleThemeChange(mode)}
                  className="min-h-11 rounded-xl text-xs font-medium border cursor-pointer"
                  style={{
                    backgroundColor: theme === mode ? "var(--accent-primary)" : "var(--bg-subtle)",
                    color: theme === mode ? "#FFFFFF" : "var(--text-primary)",
                    borderColor: theme === mode ? "var(--accent-primary)" : "var(--border-subtle)",
                  }}
                >
                  {t(`settings.themes.${mode}`)}
                </button>
              ))}
            </div>
          </Field>
        </div>
      </Card>

      {/* iPhone PWA Install Guide */}
      <Card className="flex items-start gap-3.5">
        <div
          className="w-10 h-10 rounded-xl grid place-items-center shrink-0"
          style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
        >
          <Smartphone className="w-5 h-5" />
        </div>
        <div>
          <h2 className="font-editorial text-lg font-semibold">{t("settings.pwaSection")}</h2>
          <p className="text-sm mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {t("settings.pwaGuide")}
          </p>
        </div>
      </Card>

      {/* Transparent Roadmap Status (honest disclosure of future phases) */}
      <Card className="flex items-start gap-3.5">
        <div
          className="w-10 h-10 rounded-xl grid place-items-center shrink-0"
          style={{ backgroundColor: "var(--accent-primary-soft)", color: "var(--accent-primary)" }}
        >
          <Sparkles className="w-5 h-5" />
        </div>
        <div className="flex flex-col gap-2">
          <h2 className="font-editorial text-lg font-semibold">{t("settings.roadmapSection")}</h2>
          <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {t("settings.roadmapNote")}
          </p>
          <ul className="text-xs list-disc pl-4 flex flex-col gap-1" style={{ color: "var(--text-secondary)" }}>
            <li>{t("settings.roadmapItems.phase2")}</li>
            <li>{t("settings.roadmapItems.phase3")}</li>
            <li>{t("settings.roadmapItems.phase4")}</li>
          </ul>
        </div>
      </Card>

      {/* Danger zone: Account deletion */}
      <Card className="border-[var(--danger)]/40">
        <h2 className="font-editorial text-lg font-semibold" style={{ color: "var(--danger)" }}>
          {t("settings.dangerSection")}
        </h2>
        <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {t("settings.deleteAccountHint")}
        </p>
        <form onSubmit={handleDeleteAccount} className="mt-4 grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
          <Field label={t("auth.password")}>
            <Input
              type="password"
              required
              value={deletePassword}
              onChange={(e) => setDeletePassword(e.target.value)}
            />
          </Field>
          <Field label={t("settings.typeDelete")}>
            <Input
              required
              value={deleteConfirm}
              onChange={(e) => setDeleteConfirm(e.target.value)}
              placeholder="DELETE"
            />
          </Field>
          <Button type="submit" variant="danger" disabled={deleting || deleteConfirm.toUpperCase() !== "DELETE"}>
            <Trash2 className="w-4 h-4" />
            {t("app.delete")}
          </Button>
        </form>
      </Card>
    </div>
  );
}
