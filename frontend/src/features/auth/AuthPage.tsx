import React, { useState } from "react";
import { Eye, EyeOff, Fingerprint } from "lucide-react";
import { api } from "@/lib/api";
import { getPasskeyAssertion, isWebAuthnSupported } from "@/lib/webauthn";
import { useAuth } from "@/app/AuthProvider";
import { useI18n } from "@/i18n";
import { Button, Field, Input } from "@/components/ui/Primitives";

export function AuthPage() {
  const { status, applySession, connectionError, sessionExpired, refreshAuth } = useAuth();
  const { locale, setLocale, t } = useI18n();
  const isFr = locale !== "en";

  const isBootstrap = status !== null && !status.initialized;
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [displayName, setDisplayName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [passkeyLoading, setPasskeyLoading] = useState(false);

  const activeMode = isBootstrap ? "bootstrap" : mode;
  const canUsePasskey = activeMode === "login" && Boolean(status?.has_passkeys) && isWebAuthnSupported();

  const handlePasskeyLogin = async () => {
    setError(null);
    setPasskeyLoading(true);
    try {
      const { challenge_token, options } = await api.beginPasskeyLogin(email.trim() || undefined);
      const credential = await getPasskeyAssertion(options);
      const session = await api.finishPasskeyLogin({ challenge_token, credential });
      applySession(session);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("app.errorGeneric"));
    } finally {
      setPasskeyLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    const formData = new FormData(e.currentTarget);
    const submittedEmail = String(formData.get("username") ?? email).trim();
    const submittedPassword = String(formData.get("password") ?? password);
    const submittedDisplayName = String(formData.get("display_name") ?? displayName).trim();
    try {
      if (activeMode === "bootstrap") {
        const res = await api.bootstrap({
          email: submittedEmail,
          password: submittedPassword,
          display_name: submittedDisplayName || undefined,
          locale,
        });
        applySession(res);
      } else if (activeMode === "register") {
        const res = await api.register({
          email: submittedEmail,
          password: submittedPassword,
          display_name: submittedDisplayName || undefined,
          locale,
        });
        applySession(res);
      } else {
        const res = await api.login({ email: submittedEmail, password: submittedPassword });
        applySession(res);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : t("app.errorGeneric"));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-dvh flex items-center justify-center p-4 sm:p-8 safe-top safe-bottom">
      <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-[1.08fr_1fr] gap-6 lg:gap-8 items-stretch animate-enter">
        {/* Editorial Brand Showcase Panel (Desktop) */}
        <aside className="hidden lg:flex surface-hero rounded-3xl p-10 flex-col justify-between relative overflow-hidden">
          <svg
            aria-hidden="true"
            viewBox="0 0 360 360"
            className="pointer-events-none absolute -right-16 -bottom-16 w-80 h-80 opacity-[0.09]"
          >
            <circle cx="180" cy="180" r="150" fill="none" stroke="#DF9E64" strokeWidth="1.5" />
            <circle cx="180" cy="180" r="112" fill="none" stroke="#DF9E64" strokeWidth="1" strokeDasharray="5 7" />
            <circle cx="180" cy="180" r="74" fill="none" stroke="#DF9E64" strokeWidth="1" />
          </svg>

          <div className="flex items-center gap-3.5 relative">
            <img src="/icons/icon.svg" alt="BaristApp" className="w-11 h-11 rounded-2xl shadow-md" />
            <div>
              <div className="font-editorial text-2xl font-semibold leading-none tracking-[-0.03em]">
                BaristApp
              </div>
              <div className="text-xs mt-1 font-editorial italic text-[#FAF5EE]/65">
                {t("app.slogan")}
              </div>
            </div>
          </div>

          <div className="my-12 relative">
            <p className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[#DF9E64]">
              {isFr ? "Carnet de spécialité" : "Specialty Coffee Atelier"}
            </p>
            <h2 className="font-editorial text-4xl font-medium mt-3 leading-[1.1] tracking-[-0.03em]">
              {isFr
                ? "Chaque tasse raconte un réglage précis."
                : "Every cup tells a story of precision."}
            </h2>
            <p className="text-sm mt-4 leading-relaxed text-[#FAF5EE]/70 max-w-sm">
              {isFr
                ? "Journal d'extraction, chronomètre de précision, dial-in guidé et bibliothèque de lots — auto-hébergé, privé et pensé pour votre rituel quotidien."
                : "Extraction journal, precision stopwatch, guided dial-in and coffee cellar — self-hosted, private, and crafted for your daily brew."}
            </p>
          </div>

          <div className="grid grid-cols-3 gap-4 pt-6 border-t border-white/10 text-xs relative">
            <div>
              <div className="font-telemetry text-sm font-semibold text-[#DF9E64]">100%</div>
              <div className="text-[#FAF5EE]/60 mt-0.5">{isFr ? "Auto-hébergé" : "Self-hosted"}</div>
            </div>
            <div>
              <div className="font-telemetry text-sm font-semibold text-[#DF9E64]">PWA</div>
              <div className="text-[#FAF5EE]/60 mt-0.5">{isFr ? "Hors-ligne iOS" : "Offline-ready"}</div>
            </div>
            <div>
              <div className="font-telemetry text-sm font-semibold text-[#DF9E64]">0 €</div>
              <div className="text-[#FAF5EE]/60 mt-0.5">{isFr ? "Sans clé API" : "No API needed"}</div>
            </div>
          </div>
        </aside>

        {/* Auth Form Panel */}
        <div className="w-full max-w-md mx-auto lg:max-w-none flex flex-col justify-center gap-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 lg:hidden">
              <img src="/icons/icon.svg" alt="BaristApp" className="w-10 h-10 rounded-xl shadow-xs" />
              <div>
                <div className="font-editorial text-2xl font-semibold leading-none">BaristApp</div>
                <div className="text-xs italic font-editorial mt-0.5" style={{ color: "var(--text-muted)" }}>
                  {t("app.slogan")}
                </div>
              </div>
            </div>

            <div
              className="inline-flex rounded-full p-1 border text-xs font-semibold ml-auto"
              style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
            >
              {(["fr", "en"] as const).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLocale(code)}
                  className="px-3 py-1 rounded-full uppercase cursor-pointer"
                  style={
                    locale === code
                      ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                      : { color: "var(--text-secondary)" }
                  }
                >
                  {code}
                </button>
              ))}
            </div>
          </div>

          <div className="surface-card rounded-3xl p-6 sm:p-8">
            <h1 className="font-editorial text-3xl font-medium tracking-[-0.025em]">
              {activeMode === "bootstrap"
                ? t("auth.setupTitle")
                : activeMode === "register"
                  ? t("auth.registerTitle")
                  : t("auth.loginTitle")}
            </h1>
            <p className="text-sm mt-2 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
              {activeMode === "bootstrap"
                ? t("auth.setupSubtitle")
                : activeMode === "register"
                  ? t("auth.registerSubtitle")
                  : t("auth.loginSubtitle")}
            </p>

            {sessionExpired && (
              <div
                role="status"
                className="mt-4 rounded-xl px-3.5 py-2.5 text-xs font-medium border"
                style={{
                  backgroundColor: "var(--accent-warm-soft)",
                  borderColor: "var(--accent-warm)",
                  color: "var(--accent-warm)",
                }}
              >
                {isFr
                  ? "Votre session a expiré. Reconnectez-vous pour reprendre."
                  : "Your session has expired. Sign in again to continue."}
              </div>
            )}

            {connectionError && (
              <div
                role="alert"
                className="mt-4 rounded-xl px-3.5 py-2.5 text-xs border flex items-center justify-between gap-3"
                style={{
                  backgroundColor: "var(--danger-soft)",
                  borderColor: "var(--danger)",
                  color: "var(--danger)",
                }}
              >
                <span>
                  {isFr
                    ? "Serveur BaristApp injoignable. Vérifiez votre connexion."
                    : "Unable to reach the BaristApp server. Check your connection."}
                </span>
                <Button size="sm" variant="secondary" onClick={() => void refreshAuth()}>
                  {isFr ? "Réessayer" : "Retry"}
                </Button>
              </div>
            )}

            <form
              key={activeMode}
              method="post"
              autoComplete="on"
              onSubmit={handleSubmit}
              className="mt-6 flex flex-col gap-4"
            >
              {(activeMode === "bootstrap" || activeMode === "register") && (
                <Field label={t("auth.displayName")} hint={t("app.optional")} htmlFor="auth-name">
                  <Input
                    id="auth-name"
                    name="display_name"
                    type="text"
                    autoComplete="name"
                    className="text-base sm:text-sm"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    placeholder={t("onboarding.namePlaceholder")}
                  />
                </Field>
              )}

              <Field label={t("auth.email")} htmlFor="auth-email">
                <Input
                  id="auth-email"
                  name="username"
                  type="email"
                  inputMode="email"
                  required
                  autoComplete="username"
                  autoCapitalize="none"
                  autoCorrect="off"
                  spellCheck={false}
                  className="text-base sm:text-sm"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="vous@exemple.com"
                />
              </Field>

              <Field
                label={t("auth.password")}
                hint={activeMode !== "login" ? t("auth.passwordHint") : undefined}
                htmlFor="auth-password"
              >
                <div className="relative">
                  <Input
                    id="auth-password"
                    name="password"
                    type={showPassword ? "text" : "password"}
                    required
                    minLength={activeMode === "login" ? 1 : 10}
                    autoComplete={activeMode === "login" ? "current-password" : "new-password"}
                    autoCapitalize="none"
                    autoCorrect="off"
                    spellCheck={false}
                    className="text-base sm:text-sm pr-11"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                  <button
                    type="button"
                    tabIndex={-1}
                    onClick={() => setShowPassword((v) => !v)}
                    aria-label={
                      showPassword
                        ? isFr
                          ? "Masquer le mot de passe"
                          : "Hide password"
                        : isFr
                          ? "Afficher le mot de passe"
                          : "Show password"
                    }
                    className="absolute right-1.5 top-1/2 -translate-y-1/2 min-h-9 min-w-9 grid place-items-center rounded-lg hover:bg-[var(--bg-subtle)] cursor-pointer"
                    style={{ color: "var(--text-muted)" }}
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </Field>

              {error && (
                <div
                  role="alert"
                  className="rounded-xl px-3.5 py-2.5 text-sm border"
                  style={{
                    backgroundColor: "var(--danger-soft)",
                    borderColor: "var(--danger)",
                    color: "var(--danger)",
                  }}
                >
                  {error}
                </div>
              )}

              <Button type="submit" size="lg" disabled={submitting} className="w-full mt-2">
                {submitting
                  ? t("app.loading")
                  : activeMode === "login"
                    ? t("auth.signIn")
                    : t("auth.createAccount")}
              </Button>

              {canUsePasskey && (
                <Button
                  type="button"
                  variant="secondary"
                  size="lg"
                  disabled={passkeyLoading}
                  onClick={() => void handlePasskeyLogin()}
                  className="w-full"
                >
                  <Fingerprint className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                  {passkeyLoading
                    ? t("app.loading")
                    : isFr
                      ? "Se connecter avec Face ID / Passkey"
                      : "Sign in with Face ID / Passkey"}
                </Button>
              )}
            </form>

            {!isBootstrap && status?.allow_registration && (
              <div className="mt-6 pt-5 border-t text-center" style={{ borderColor: "var(--border-subtle)" }}>
                <button
                  type="button"
                  onClick={() => {
                    setError(null);
                    setMode(mode === "login" ? "register" : "login");
                  }}
                  className="text-sm font-medium cursor-pointer underline underline-offset-4"
                  style={{ color: "var(--accent-warm)" }}
                >
                  {mode === "login" ? t("auth.switchToRegister") : t("auth.switchToLogin")}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
