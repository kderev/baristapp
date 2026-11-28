import React, { useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/app/AuthProvider";
import { useI18n } from "@/i18n";
import { Button, Card, Field, Input } from "@/components/ui/Primitives";

export function AuthPage() {
  const { status, applySession } = useAuth();
  const { locale, setLocale, t } = useI18n();

  const isBootstrap = status !== null && !status.initialized;
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const activeMode = isBootstrap ? "bootstrap" : mode;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (activeMode === "bootstrap") {
        const res = await api.bootstrap({
          email,
          password,
          display_name: displayName || undefined,
          locale,
        });
        applySession(res);
      } else if (activeMode === "register") {
        const res = await api.register({
          email,
          password,
          display_name: displayName || undefined,
          locale,
        });
        applySession(res);
      } else {
        const res = await api.login({ email, password });
        applySession(res);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : t("app.errorGeneric"));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-dvh flex flex-col items-center justify-center p-4 safe-top safe-bottom">
      <div className="w-full max-w-md flex flex-col gap-6 animate-enter">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <img src="/icons/icon.svg" alt="BaristApp" className="w-11 h-11 rounded-2xl shadow-sm" />
            <div>
              <div className="font-editorial text-2xl font-semibold leading-none">BaristApp</div>
              <div className="text-xs mt-1" style={{ color: "var(--text-muted)" }}>
                {t("app.slogan")}
              </div>
            </div>
          </div>

          <div
            className="inline-flex rounded-xl p-1 border text-xs font-semibold"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            {(["fr", "en"] as const).map((code) => (
              <button
                key={code}
                type="button"
                onClick={() => setLocale(code)}
                className="px-2.5 py-1 rounded-lg uppercase cursor-pointer"
                style={
                  locale === code
                    ? { backgroundColor: "var(--accent-primary)", color: "#FFFFFF" }
                    : { color: "var(--text-secondary)" }
                }
              >
                {code}
              </button>
            ))}
          </div>
        </div>

        <Card className="p-6 sm:p-7">
          <h1 className="font-editorial text-2xl font-semibold">
            {activeMode === "bootstrap"
              ? t("auth.setupTitle")
              : activeMode === "register"
                ? t("auth.registerTitle")
                : t("auth.loginTitle")}
          </h1>
          <p className="text-sm mt-1.5 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {activeMode === "bootstrap"
              ? t("auth.setupSubtitle")
              : activeMode === "register"
                ? t("auth.registerSubtitle")
                : t("auth.loginSubtitle")}
          </p>

          <form onSubmit={handleSubmit} className="mt-6 flex flex-col gap-4">
            {(activeMode === "bootstrap" || activeMode === "register") && (
              <Field label={t("auth.displayName")} hint={t("app.optional")} htmlFor="auth-name">
                <Input
                  id="auth-name"
                  type="text"
                  autoComplete="name"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  placeholder={t("onboarding.namePlaceholder")}
                />
              </Field>
            )}

            <Field label={t("auth.email")} htmlFor="auth-email">
              <Input
                id="auth-email"
                type="email"
                required
                autoComplete="email"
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
              <Input
                id="auth-password"
                type="password"
                required
                minLength={activeMode === "login" ? 1 : 10}
                autoComplete={activeMode === "login" ? "current-password" : "new-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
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

            <Button type="submit" size="lg" disabled={submitting} className="w-full mt-1">
              {submitting
                ? t("app.loading")
                : activeMode === "login"
                  ? t("auth.signIn")
                  : t("auth.createAccount")}
            </Button>
          </form>

          {!isBootstrap && status?.allow_registration && (
            <div className="mt-5 pt-4 border-t text-center" style={{ borderColor: "var(--border-subtle)" }}>
              <button
                type="button"
                onClick={() => {
                  setError(null);
                  setMode(mode === "login" ? "register" : "login");
                }}
                className="text-sm font-medium cursor-pointer underline underline-offset-4"
                style={{ color: "var(--accent-primary)" }}
              >
                {mode === "login" ? t("auth.switchToRegister") : t("auth.switchToLogin")}
              </button>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
