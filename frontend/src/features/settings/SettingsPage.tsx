import React, { lazy, Suspense, useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Bot,
  CheckCircle2,
  Download,
  Fingerprint,
  HardDrive,
  LogOut,
  Smartphone,
  Sparkles,
  Trash2,
} from "lucide-react";
import { api } from "@/lib/api";
import { clearUserOfflineData } from "@/lib/offlineDb";
import { createPasskeyCredential, isWebAuthnSupported } from "@/lib/webauthn";
import { useAuth } from "@/app/AuthProvider";
import { useTheme } from "@/app/ThemeProvider";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type {
  AIProviderType,
  ExperienceLevel,
  LocaleCode,
  ThemeMode,
  TimerConvention,
} from "@/lib/types";
import { Badge, Button, Card, ConfirmModal, type Confirmation, Field, Input, Select } from "@/components/ui/Primitives";
import { CURRENT_RELEASE_VERSION } from "@/data/releases";

const WhatsNewModal = lazy(() =>
  import("@/components/whatsnew/WhatsNewModal").then((m) => ({ default: m.WhatsNewModal }))
);

export function SettingsPage() {
  const { session, logout, refreshAuth, setHasPasskeys } = useAuth();
  const { theme, setTheme } = useTheme();
  const { locale, setLocale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [confirmation, setConfirmation] = useState<Confirmation | null>(null);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const { data: sessions = [], isError: sessionsError } = useQuery({
    queryKey: ["auth-sessions"],
    queryFn: api.listSessions,
  });
  const refreshSessions = () => void queryClient.invalidateQueries({ queryKey: ["auth-sessions"] });
  const revoke = useMutation({
    mutationFn: api.revokeSession,
    onSuccess: refreshSessions,
    onError: () => notify(t("app.errorGeneric"), "error"),
  });
  const changePassword = useMutation({
    mutationFn: () => api.changePassword(currentPassword, newPassword),
    onSuccess: () => {
      setCurrentPassword("");
      setNewPassword("");
      refreshSessions();
      notify(isFr ? "Mot de passe modifié. Les autres sessions ont été fermées." : "Password changed. Other sessions signed out.");
    },
    onError: () => notify(isFr ? "Échec de la modification. Vérifiez le mot de passe actuel." : "Change failed. Check your current password.", "error"),
  });
  const [whatsNewOpen, setWhatsNewOpen] = useState(false);

  const { data: profile } = useQuery({
    queryKey: ["profile"],
    queryFn: api.getProfile,
  });

  const { data: aiConfig } = useQuery({
    queryKey: ["ai-config"],
    queryFn: api.getAIConfig,
  });

  const { data: passkeys = [] } = useQuery({
    queryKey: ["passkeys"],
    queryFn: api.listPasskeys,
  });
  const [passkeyBusy, setPasskeyBusy] = useState(false);

  const isAdmin = session?.user.role === "admin";
  const { data: backupsData } = useQuery({
    queryKey: ["backups"],
    queryFn: api.listBackups,
    enabled: isAdmin,
  });

  const [displayName, setDisplayName] = useState("");
  const [experienceLevel, setExperienceLevel] = useState<ExperienceLevel>("amateur");
  const [defaultTimer, setDefaultTimer] = useState<TimerConvention>("pump_start");

  // AI provider settings
  const [aiEnabled, setAiEnabled] = useState(false);
  const [aiProvider, setAiProvider] = useState<AIProviderType>("none");
  const [aiModel, setAiModel] = useState("");
  const [aiBaseUrl, setAiBaseUrl] = useState("");
  const [aiKeyInput, setAiKeyInput] = useState("");
  const [aiLimit, setAiLimit] = useState("100");
  const [shareContext, setShareContext] = useState(false);
  const [aiAllowScan, setAiAllowScan] = useState(false);
  const [testResult, setTestResult] = useState<{ ok: boolean; detail: string; latency?: number | null } | null>(null);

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

  useEffect(() => {
    if (aiConfig) {
      setAiEnabled(aiConfig.enabled);
      setAiProvider(aiConfig.provider);
      setAiModel(aiConfig.model_name ?? "");
      setAiBaseUrl(aiConfig.api_base_url ?? "");
      setAiLimit(String(aiConfig.monthly_request_limit));
      setShareContext(aiConfig.share_profile_context);
      setAiAllowScan(aiConfig.allow_image_scan_external);
    }
  }, [aiConfig]);

  const updateProfileMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateProfile(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["profile"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      notify(t("settings.savedToast"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const updateAIMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateAIConfig(payload),
    onSuccess: () => {
      setAiKeyInput("");
      setTestResult(null);
      void queryClient.invalidateQueries({ queryKey: ["ai-config"] });
      notify(t("settings.savedToast"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const testAIMutation = useMutation({
    mutationFn: api.testAIConnection,
    onSuccess: (res) => {
      setTestResult({ ok: res.ok, detail: res.detail, latency: res.latency_ms });
    },
    onError: (err) => {
      setTestResult({ ok: false, detail: err instanceof Error ? err.message : t("app.errorGeneric") });
    },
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

  const handleSaveAI = (e: React.FormEvent) => {
    e.preventDefault();
    updateAIMutation.mutate({
      enabled: aiEnabled && aiProvider !== "none",
      provider: aiProvider,
      model_name: aiModel.trim() || null,
      api_base_url: aiBaseUrl.trim() || null,
      api_key: aiKeyInput.trim() || undefined,
      monthly_request_limit: Math.max(1, parseInt(aiLimit || "100", 10)),
      share_profile_context: shareContext,
      allow_image_scan_external: aiAllowScan,
    });
  };

  const handleLocaleChange = (next: LocaleCode) => {
    setLocale(next);
    updateProfileMutation.mutate({ locale: next }, {
      onSuccess: () => void queryClient.invalidateQueries(),
    });
  };

  const handleThemeChange = (next: ThemeMode) => {
    setTheme(next);
    updateProfileMutation.mutate({ theme: next });
  };

  const deletePasskeyMutation = useMutation({
    mutationFn: (id: string) => api.deletePasskey(id),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["passkeys"] });
      notify(isFr ? "Passkey supprimée." : "Passkey removed.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleAddPasskey = async () => {
    setPasskeyBusy(true);
    try {
      const { challenge_token, options } = await api.beginPasskeyRegistration();
      const credential = await createPasskeyCredential(options);
      const ua = navigator.userAgent;
      const defaultName = /iPhone/i.test(ua)
        ? "iPhone (Face ID)"
        : /iPad/i.test(ua)
          ? "iPad"
          : /Macintosh/i.test(ua)
            ? "Mac (Touch ID)"
            : "Passkey";
      await api.finishPasskeyRegistration({
        challenge_token,
        credential,
        device_name: defaultName,
      });
      setHasPasskeys(true);
      void queryClient.invalidateQueries({ queryKey: ["passkeys"] });
      notify(isFr ? "Face ID / Passkey activé sur cet appareil !" : "Face ID / Passkey enabled!");
    } catch (err) {
      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
    } finally {
      setPasskeyBusy(false);
    }
  };

  const runBackupMutation = useMutation({
    mutationFn: api.runBackupNow,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["backups"] });
      notify(isFr ? "Sauvegarde créée !" : "Backup created!");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteBackupMutation = useMutation({
    mutationFn: (filename: string) => api.deleteBackup(filename),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["backups"] });
      notify(isFr ? "Sauvegarde supprimée." : "Backup deleted.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleDeleteAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setDeleting(true);
    const deletingUserId = session?.user.id ?? null;
    try {
      await api.deleteAccount({ password: deletePassword, confirm_text: deleteConfirm });
      await clearUserOfflineData(deletingUserId);
      queryClient.clear();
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

      {/* Mobile / Quick Navigation Hub for secondary sections */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 lg:hidden">
        {[
          { to: "/budget", label: "Coffee Budget" },
          { to: "/passport", label: "Coffee Passport" },
          { to: "/academy", label: "Coffee Academy" },
          { to: "/equipment", label: t("nav.equipment") },
          { to: "/dial-in", label: t("dialIn.title") },
          { to: "/history", label: t("nav.history") },
          { to: "/stats", label: locale === "en" ? "Statistics" : "Statistiques" },
          { to: "/recipes", label: locale === "en" ? "Recipes" : "Recettes" },
          { to: "/discovery", label: locale === "en" ? "Discovery" : "Découverte" },
          { to: "/maintenance", label: locale === "en" ? "Maintenance" : "Entretien" },
          { to: "/integrations", label: locale === "en" ? "Data & Alerts" : "Export & Alertes" },
        ].map((item) => (
          <Link key={item.to} to={item.to}>
            <Card className="p-3 text-center text-xs font-medium hover:border-[var(--accent-primary)]">
              {item.label}
            </Card>
          </Link>
        ))}
      </div>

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
                    color: locale === code ? "var(--accent-primary-fg)" : "var(--text-primary)",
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
                    color: theme === mode ? "var(--accent-primary-fg)" : "var(--text-primary)",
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

      <ConfirmModal request={confirmation} onClose={() => setConfirmation(null)} />
      <Card className="flex flex-col gap-4">
        <h2 className="font-editorial text-xl font-semibold">{isFr ? "Sécurité du compte" : "Account security"}</h2>
        <form className="flex flex-col gap-3" onSubmit={(event) => {
          event.preventDefault();
          changePassword.mutate();
        }}>
          <div className="grid gap-3 sm:grid-cols-2">
            <Field label={isFr ? "Mot de passe actuel" : "Current password"}>
              <Input type="password" autoComplete="current-password" required maxLength={128}
                value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
            </Field>
            <Field label={isFr ? "Nouveau mot de passe" : "New password"} hint={isFr ? "10 caractères minimum" : "At least 10 characters"}>
              <Input type="password" autoComplete="new-password" required minLength={10} maxLength={128}
                value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
            </Field>
          </div>
          <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
            {isFr ? "Les autres appareils seront déconnectés." : "Your other devices will be signed out."}
          </p>
          <Button className="self-start" type="submit" disabled={changePassword.isPending}>
            {isFr ? "Modifier le mot de passe" : "Change password"}
          </Button>
        </form>
        <h3 className="font-semibold">{isFr ? "Sessions actives" : "Active sessions"}</h3>
        {sessionsError && <p role="alert">{t("app.errorGeneric")}</p>}
        {sessions.map((row) => (
          <div key={row.id} className="flex items-center justify-between gap-3 border-t pt-3" style={{ borderColor: "var(--border-subtle)" }}>
            <div className="min-w-0 text-xs">
              <p className="break-words">{row.user_agent || (isFr ? "Appareil inconnu" : "Unknown device")}</p>
              <p style={{ color: "var(--text-muted)" }}>{isFr ? "Dernière activité" : "Last active"} · {new Date(row.last_seen_at).toLocaleString(locale)}</p>
            </div>
            {row.current ? <Badge tone="olive">{isFr ? "Ici" : "Current"}</Badge> : (
              <Button size="sm" variant="secondary" disabled={revoke.isPending} onClick={() => revoke.mutate(row.id)}>
                {isFr ? "Déconnecter" : "Sign out"}
              </Button>
            )}
          </div>
        ))}
        {sessions.some((row) => !row.current) && (
          <Button variant="secondary" disabled={revoke.isPending} onClick={() => revoke.mutate("others")}>
            {isFr ? "Fermer les autres sessions" : "Sign out other sessions"}
          </Button>
        )}
      </Card>

      {/* Face ID / Passkeys (WebAuthn) */}
      <Card className="flex flex-col gap-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            <div
              className="w-10 h-10 rounded-full grid place-items-center shrink-0"
              style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
            >
              <Fingerprint className="w-5 h-5" />
            </div>
            <div>
              <h2 className="font-editorial text-xl font-medium">
                {isFr ? "Connexion par Face ID / Passkey" : "Face ID / Passkey sign-in"}
              </h2>
              <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {isFr
                  ? "Connectez-vous instantanément avec Face ID sur iPhone ou Touch ID sur Mac (nécessite HTTPS)."
                  : "Sign in instantly with Face ID on iPhone or Touch ID on Mac (requires HTTPS)."}
              </p>
            </div>
          </div>
          {isWebAuthnSupported() && (
            <Button size="sm" variant="warm" disabled={passkeyBusy} onClick={() => void handleAddPasskey()}>
              <Fingerprint className="w-3.5 h-3.5" />
              {passkeyBusy
                ? t("app.loading")
                : isFr
                  ? "Activer sur cet appareil"
                  : "Enable on this device"}
            </Button>
          )}
        </div>

        {passkeys.length > 0 && (
          <div className="divide-y border-t" style={{ borderColor: "var(--border-subtle)" }}>
            {passkeys.map((pk) => (
              <div
                key={pk.id}
                className="py-2.5 flex items-center justify-between gap-3 text-xs"
                style={{ borderColor: "var(--border-subtle)" }}
              >
                <div>
                  <div className="font-medium text-sm">{pk.device_name}</div>
                  <div style={{ color: "var(--text-muted)" }}>
                    {isFr ? "Ajoutée le" : "Added"} {new Date(pk.created_at).toLocaleDateString()}
                  </div>
                </div>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => setConfirmation({ message: pk.device_name, confirm: () => deletePasskeyMutation.mutate(pk.id) })}
                  aria-label={t("app.delete")}
                >
                  <Trash2 className="w-3.5 h-3.5" style={{ color: "var(--danger)" }} />
                </Button>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* AI Provider Configuration (100% Optional) */}
      <Card className="flex flex-col gap-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="font-editorial text-xl font-semibold flex items-center gap-2">
              <Bot className="w-5 h-5 shrink-0" style={{ color: "var(--accent-primary)" }} />
              {t("aiSettings.title")}
            </h2>
            <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
              {t("aiSettings.subtitle")}
            </p>
          </div>
          {aiConfig && (
            <Badge tone="neutral" className="font-telemetry shrink-0">
              {t("aiSettings.usageCount", {
                used: aiConfig.requests_used_month,
                limit: aiConfig.monthly_request_limit,
              })}
            </Badge>
          )}
        </div>

        <form onSubmit={handleSaveAI} className="flex flex-col gap-3.5">
          <label className="inline-flex items-center gap-2 text-sm font-medium cursor-pointer">
            <input
              type="checkbox"
              checked={aiEnabled}
              onChange={(e) => setAiEnabled(e.target.checked)}
              className="accent-[var(--accent-primary)]"
            />
            {t("aiSettings.enableLabel")}
          </label>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("aiSettings.provider")}>
              <Select
                value={aiProvider}
                onChange={(e) => setAiProvider(e.target.value as AIProviderType)}
              >
                {(["none", "ollama", "openai", "anthropic", "gemini", "openrouter", "openai_compatible"] as AIProviderType[]).map((p) => (
                  <option key={p} value={p}>
                    {t(`aiSettings.providers.${p}`)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label={t("aiSettings.model")} hint={t("app.optional")}>
              <Input
                value={aiModel}
                onChange={(e) => setAiModel(e.target.value)}
                placeholder="Ex. llama3.2, gpt-4o-mini, gemini-2.0-flash"
              />
            </Field>
            <Field label={t("aiSettings.baseUrl")} hint={aiProvider === "ollama" ? "LAN OK" : t("app.optional")}>
              <Input
                value={aiBaseUrl}
                onChange={(e) => setAiBaseUrl(e.target.value)}
                placeholder={aiProvider === "ollama" ? "http://192.168.1.50:11434" : "https://..."}
              />
            </Field>
            <Field label={t("aiSettings.monthlyLimit")}>
              <Input
                type="number"
                min={1}
                max={10000}
                value={aiLimit}
                onChange={(e) => setAiLimit(e.target.value)}
                className="font-telemetry"
              />
            </Field>
          </div>

          {aiProvider !== "none" && aiProvider !== "ollama" && (
            <Field
              label={t("aiSettings.apiKey")}
              hint={aiConfig?.key_hint ? `Saved: ${aiConfig.key_hint}` : undefined}
            >
              <div className="flex gap-2">
                <Input
                  name="ai_api_key"
                  type="password"
                  autoComplete="off"
                  value={aiKeyInput}
                  onChange={(e) => setAiKeyInput(e.target.value)}
                  placeholder={t("aiSettings.apiKeyPlaceholder")}
                />
                {aiConfig?.has_api_key && (
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => updateAIMutation.mutate({ clear_api_key: true })}
                  >
                    {t("aiSettings.clearKey")}
                  </Button>
                )}
              </div>
            </Field>
          )}

          <label className="inline-flex items-center gap-2 text-xs cursor-pointer" style={{ color: "var(--text-secondary)" }}>
            <input
              type="checkbox"
              checked={aiAllowScan}
              onChange={(e) => setAiAllowScan(e.target.checked)}
              className="accent-[var(--accent-primary)]"
            />
            {t("aiSettings.allowExternalScan")}
          </label>

          <label className="inline-flex items-center gap-2 text-xs cursor-pointer">
            <input type="checkbox" checked={shareContext} onChange={(event) => setShareContext(event.target.checked)} />
            {isFr ? "Partager mon profil, mon matériel et mes dégustations avec le fournisseur IA" :
              "Share my profile, equipment and tasting history with the AI provider"}
          </label>

          {testResult && (
            <div
              className="rounded-xl px-3.5 py-2.5 text-xs border flex items-center gap-2"
              style={{
                backgroundColor: testResult.ok ? "var(--accent-primary-soft)" : "var(--danger-soft)",
                borderColor: testResult.ok ? "var(--accent-primary)" : "var(--danger)",
                color: testResult.ok ? "var(--accent-primary)" : "var(--danger)",
              }}
            >
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>
                {testResult.detail}
                {testResult.latency ? ` (${testResult.latency} ms)` : ""}
              </span>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-end gap-2">
            <Button
              variant="secondary"
              size="sm"
              disabled={testAIMutation.isPending}
              onClick={() => testAIMutation.mutate()}
            >
              {t("aiSettings.testConnection")}
            </Button>
            <Button type="submit" disabled={updateAIMutation.isPending}>
              {t("app.save")}
            </Button>
          </div>
        </form>
      </Card>

      {/* Automated SQLite WAL Backups (Admin) */}
      {isAdmin && (
        <Card className="flex flex-col gap-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="flex items-start gap-3">
              <div
                className="w-10 h-10 rounded-full grid place-items-center shrink-0"
                style={{ backgroundColor: "var(--accent-sage-soft)", color: "var(--accent-sage)" }}
              >
                <HardDrive className="w-5 h-5" />
              </div>
              <div>
                <h2 className="font-editorial text-xl font-medium">
                  {isFr ? "Sauvegardes automatiques" : "Automated backups"}
                </h2>
                <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                  {isFr
                    ? `Sauvegarde quotidienne à chaud SQLite WAL + photos dans /app/data/backups/ (rotation : ${backupsData?.retention_count ?? 7} archives).`
                    : `Daily online SQLite WAL + photos backup in /app/data/backups/ (retention: ${backupsData?.retention_count ?? 7} archives).`}
                </p>
              </div>
            </div>
            <Button
              size="sm"
              variant="secondary"
              disabled={runBackupMutation.isPending}
              onClick={() => runBackupMutation.mutate()}
            >
              <HardDrive className="w-3.5 h-3.5" />
              {runBackupMutation.isPending
                ? t("app.loading")
                : isFr
                  ? "Sauvegarder maintenant"
                  : "Backup now"}
            </Button>
          </div>

          {backupsData && backupsData.backups.length > 0 ? (
            <div className="divide-y border-t" style={{ borderColor: "var(--border-subtle)" }}>
              {backupsData.backups.map((b) => (
                <div
                  key={b.filename}
                  className="py-2.5 flex items-center justify-between gap-3 text-xs"
                  style={{ borderColor: "var(--border-subtle)" }}
                >
                  <div className="min-w-0">
                    <div className="font-telemetry font-medium truncate">{b.filename}</div>
                    <div style={{ color: "var(--text-muted)" }}>
                      {new Date(b.created_at).toLocaleString()} · {(b.size_bytes / 1024).toFixed(1)} Ko
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <a
                      href={api.getBackupDownloadUrl(b.filename)}
                      download={b.filename}
                      className="inline-flex items-center gap-1.5 min-h-8 px-3 rounded-full text-xs font-medium border hover:bg-[var(--bg-subtle)]"
                      style={{ borderColor: "var(--border-strong)", color: "var(--text-primary)" }}
                    >
                      <Download className="w-3.5 h-3.5" />
                      {isFr ? "Télécharger" : "Download"}
                    </a>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => setConfirmation({ message: b.filename, confirm: () => deleteBackupMutation.mutate(b.filename) })}
                      aria-label={t("app.delete")}
                    >
                      <Trash2 className="w-3.5 h-3.5" style={{ color: "var(--danger)" }} />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs" style={{ color: "var(--text-muted)" }}>
              {isFr
                ? "Aucune archive encore créée. Cliquez sur « Sauvegarder maintenant » ou attendez la prochaine sauvegarde quotidienne."
                : "No archive yet. Click 'Backup now' or wait for the next daily scheduled backup."}
            </p>
          )}
        </Card>
      )}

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

      {/* About BaristApp */}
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
          <div className="pt-1 flex flex-wrap gap-2">
            <Button variant="warm" size="sm" onClick={() => setWhatsNewOpen(true)}>
              <Sparkles className="w-3.5 h-3.5" />
              {isFr ? `Nouveautés v${CURRENT_RELEASE_VERSION}` : `What's new in v${CURRENT_RELEASE_VERSION}`}
            </Button>
            <Link
              to="/integrations"
              className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
              style={{
                backgroundColor: "var(--bg-surface)",
                color: "var(--text-primary)",
                borderColor: "var(--border-strong)",
              }}
            >
              {locale === "en" ? "Data Export, Alerts & Integrations" : "Import/Export, Alertes & Intégrations"}
            </Link>
          </div>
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

      {whatsNewOpen && (
        <Suspense fallback={null}>
          <WhatsNewModal open={whatsNewOpen} onClose={() => setWhatsNewOpen(false)} />
        </Suspense>
      )}
    </div>
  );
}
