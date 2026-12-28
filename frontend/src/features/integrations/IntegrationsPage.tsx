import React, { useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Bell, Bluetooth, Download, Home, Key, Upload } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, ConfirmModal, type Confirmation, Field, Input } from "@/components/ui/Primitives";

export function IntegrationsPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const importInputRef = useRef<HTMLInputElement>(null);

  const { data: prefs } = useQuery({
    queryKey: ["integration-prefs"],
    queryFn: api.getIntegrationPreferences,
  });

  const { data: notifications = [] } = useQuery({
    queryKey: ["in-app-notifications"],
    queryFn: api.listNotifications,
  });

  const [lowStock, setLowStock] = useState(true);
  const [thresholdG, setThresholdG] = useState("50");
  const [maintEnabled, setMaintEnabled] = useState(true);
  const [dialInEnabled, setDialInEnabled] = useState(true);
  const [ntfyUrl, setNtfyUrl] = useState("");
  const [ntfyTopic, setNtfyTopic] = useState("");
  const [confirmation, setConfirmation] = useState<Confirmation | null>(null);
  const [secret, setSecret] = useState("");
  const [clearSecret, setClearSecret] = useState(false);
  const [webhookUrl, setWebhookUrl] = useState("");
  const [generatedHaToken, setGeneratedHaToken] = useState<string | null>(null);
  const [importConfirm, setImportConfirm] = useState(false);

  useEffect(() => {
    if (prefs) {
      setLowStock(Boolean(prefs.low_stock_enabled));
      setThresholdG(String(prefs.low_stock_threshold_g ?? 50));
      setMaintEnabled(Boolean(prefs.maintenance_enabled));
      setDialInEnabled(Boolean(prefs.dial_in_enabled));
      setNtfyUrl(String(prefs.ntfy_url ?? ""));
      setNtfyTopic(String(prefs.ntfy_topic ?? ""));
      setWebhookUrl(String(prefs.webhook_url ?? ""));
    }
  }, [prefs]);

  const savePrefs = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateIntegrationPreferences(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["integration-prefs"] });
      void queryClient.invalidateQueries({ queryKey: ["in-app-notifications"] });
      setSecret("");
      setClearSecret(false);
      notify(t("settings.savedToast"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const revokeToken = useMutation({
    mutationFn: api.revokeHaToken,
    onSuccess: () => {
      setGeneratedHaToken(null);
      void queryClient.invalidateQueries({ queryKey: ["integration-prefs"] });
      notify(isFr ? "Jeton révoqué" : "Token revoked");
    },
    onError: () => notify(t("app.errorGeneric"), "error"),
  });

  const haTokenMutation = useMutation({
    mutationFn: api.generateHaToken,
    onSuccess: (res) => {
      setGeneratedHaToken(res.token);
      void queryClient.invalidateQueries({ queryKey: ["integration-prefs"] });
      notify(isFr ? "Jeton Home Assistant généré" : "Home Assistant token generated");
    },
  });

  const handleSavePrefs = (e: React.FormEvent) => {
    e.preventDefault();
    savePrefs.mutate({
      low_stock_enabled: lowStock,
      low_stock_threshold_g: parseFloat(thresholdG || "50"),
      maintenance_enabled: maintEnabled,
      dial_in_enabled: dialInEnabled,
      ntfy_url: ntfyUrl.trim() || null,
      ntfy_topic: ntfyTopic.trim() || null,
      webhook_url: webhookUrl.trim() || null,
      webhook_secret: clearSecret ? undefined : secret.trim() || undefined,
      clear_webhook_secret: clearSecret,
    });
  };

  const handleImportJson = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text) as Record<string, unknown>;
      const res = await api.importFullData({ ...parsed, confirm_merge: importConfirm });
      void queryClient.invalidateQueries();
      notify(
        isFr
          ? `Import OK : +${res.imported_coffees} cafés, +${res.imported_extractions} extractions (${res.skipped_extractions} doublons ignorés)`
          : `Import OK: +${res.imported_coffees} coffees, +${res.imported_extractions} extractions (${res.skipped_extractions} duplicates skipped)`
      );
    } catch (err) {
      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
    } finally {
      if (importInputRef.current) importInputRef.current.value = "";
    }
  };

  const webBluetoothSupported =
    typeof navigator !== "undefined" && "bluetooth" in navigator;

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">
          {isFr ? "Notifications, Export & Intégrations" : "Notifications, Data & Integrations"}
        </h1>
        <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
          {isFr
            ? "Alertes locales, export/import CSV & JSON, ntfy, Home Assistant et état des balances Bluetooth."
            : "Local alerts, CSV/JSON portability, ntfy, Home Assistant, and Bluetooth scale compatibility."}
        </p>
      </header>

      {/* Live In-App Notifications */}
      <Card className="flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <h2 className="font-editorial text-xl font-semibold flex items-center gap-2">
            <Bell className="w-5 h-5" style={{ color: "var(--accent-warm)" }} />
            {isFr ? "Notifications actives" : "Active alerts"}
          </h2>
          <Badge tone={notifications.length > 0 ? "warm" : "olive"}>{notifications.length}</Badge>
        </div>
        {notifications.length === 0 ? (
          <p className="text-sm" style={{ color: "var(--text-muted)" }}>
            {isFr ? "Aucune alerte en attente." : "No active notifications."}
          </p>
        ) : (
          <div className="flex flex-col gap-2">
            {notifications.map((n: any, idx: number) => (
              <Link key={idx} to={n.link || "/"}>
                <div
                  className="rounded-xl p-3 border flex items-center justify-between gap-2 hover:border-[var(--accent-primary)]"
                  style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
                >
                  <div>
                    <div className="text-sm font-medium">{n.title}</div>
                    <div className="text-xs" style={{ color: "var(--text-secondary)" }}>{n.detail}</div>
                  </div>
                  {n.severity === "warning" && <Badge tone="warm">{isFr ? "À traiter" : "Needs attention"}</Badge>}
                </div>
              </Link>
            ))}
          </div>
        )}
      </Card>

      {/* Import / Export Data Portability */}
      <Card className="flex flex-col gap-4">
        <h2 className="font-editorial text-xl font-semibold">
          {isFr ? "Importation & Exportation des données" : "Import & Export Data"}
        </h2>
        <div className="flex flex-wrap gap-2">
          <a
            href="/api/v1/data/export/extractions.csv"
            download
            className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
            style={{ backgroundColor: "var(--bg-surface)", color: "var(--text-primary)", borderColor: "var(--border-strong)" }}
          >
            <Download className="w-4 h-4" />
            Extractions (CSV)
          </a>
          <a
            href="/api/v1/data/export/coffees.csv"
            download
            className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
            style={{ backgroundColor: "var(--bg-surface)", color: "var(--text-primary)", borderColor: "var(--border-strong)" }}
          >
            <Download className="w-4 h-4" />
            {isFr ? "Cafés (CSV)" : "Coffees (CSV)"}
          </a>
          <a
            href="/api/v1/data/export/recipes.json"
            download
            className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
            style={{ backgroundColor: "var(--bg-surface)", color: "var(--text-primary)", borderColor: "var(--border-strong)" }}
          >
            <Download className="w-4 h-4" />
            {isFr ? "Recettes (JSON)" : "Recipes (JSON)"}
          </a>
          <a
            href="/api/v1/data/export/full.json"
            download
            className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full hover:opacity-90"
            style={{ backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }}
          >
            <Download className="w-4 h-4" />
            {isFr ? "Export complet (JSON)" : "Full export (JSON)"}
          </a>
        </div>

        <div className="pt-3 border-t flex flex-col gap-2.5" style={{ borderColor: "var(--border-subtle)" }}>
          <input
            ref={importInputRef}
            type="file"
            accept="application/json"
            onChange={handleImportJson}
            className="hidden"
          />
          <label className="inline-flex items-center gap-2 text-xs cursor-pointer" style={{ color: "var(--text-secondary)" }}>
            <input
              type="checkbox"
              checked={importConfirm}
              onChange={(e) => setImportConfirm(e.target.checked)}
              className="accent-[var(--accent-primary)]"
            />
            {isFr
              ? "Je confirme vouloir fusionner les données importées (déduplication automatique, aucun écrasement destructif)."
              : "I confirm merging imported data (automatic deduplication, non-destructive)."}
          </label>
          <div>
            <Button
              size="sm"
              variant="secondary"
              disabled={!importConfirm}
              onClick={() => importInputRef.current?.click()}
            >
              <Upload className="w-4 h-4" />
              {isFr ? "Importer un fichier JSON BaristApp" : "Import BaristApp JSON"}
            </Button>
          </div>
        </div>
      </Card>

      {/* Notification Preferences, ntfy & Webhooks */}
      <Card>
        <h2 className="font-editorial text-xl font-semibold mb-4">
          {isFr ? "Préférences d'alertes, ntfy & Webhooks" : "Alert Preferences, ntfy & Webhooks"}
        </h2>
        <form onSubmit={handleSavePrefs} className="flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={lowStock} onChange={(e) => setLowStock(e.target.checked)} />
              {isFr ? "Rappel stock de café faible" : "Low coffee stock reminder"}
            </label>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={maintEnabled} onChange={(e) => setMaintEnabled(e.target.checked)} />
              {isFr ? "Rappels d'entretien matériel" : "Maintenance reminders"}
            </label>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={dialInEnabled} onChange={(e) => setDialInEnabled(e.target.checked)} />
              {isFr ? "Rappels session de dial-in" : "Active dial-in reminders"}
            </label>
            <Field label={isFr ? "Seuil stock faible (g)" : "Low stock threshold (g)"}>
              <Input type="number" min={5} max={1000} value={thresholdG} onChange={(e) => setThresholdG(e.target.value)} className="font-telemetry" />
            </Field>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 pt-2 border-t" style={{ borderColor: "var(--border-subtle)" }}>
            <Field label="Serveur ntfy (optionnel)">
              <Input value={ntfyUrl} onChange={(e) => setNtfyUrl(e.target.value)} placeholder="https://ntfy.sh ou http://192.168.1.50:8085" />
            </Field>
            <Field label="Topic ntfy">
              <Input value={ntfyTopic} onChange={(e) => setNtfyTopic(e.target.value)} placeholder="baristapp-alerts" />
            </Field>
            <Field label={isFr ? "URL du webhook" : "Webhook URL"} hint={t("app.optional")}>
              <Input value={webhookUrl} onChange={(e) => setWebhookUrl(e.target.value)} placeholder="http://homeassistant.local:8123/api/webhook/..." />
            </Field>
            <Field label={isFr ? "Secret de signature du webhook" : "Webhook signing secret"}>
              <Input type="password" autoComplete="new-password" maxLength={256} disabled={clearSecret}
                value={secret} onChange={(e) => setSecret(e.target.value)}
                placeholder={prefs?.has_webhook_secret ? "••••••••" : t("app.optional")} />
            </Field>
            {prefs?.has_webhook_secret && (
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={clearSecret} onChange={(e) => setClearSecret(e.target.checked)} />
                {isFr ? "Supprimer le secret" : "Remove secret"}
              </label>
            )}
          </div>

          <div className="flex flex-wrap justify-end gap-2">
            <Button
              size="sm"
              variant="secondary"
              onClick={async () => {
                try {
                  const res = await api.testNtfy();
                  if (!res.ok) throw new Error((isFr ? "Échec du test" : "Test failed") + " (HTTP " + res.status_code + ")");
                  notify("ntfy OK");
                } catch (err) {
                  notify(err instanceof Error ? err.message : "Error", "error");
                }
              }}
            >
              Test ntfy
            </Button>
            <Button
              size="sm"
              variant="secondary"
              onClick={async () => {
                try {
                  const res = await api.testWebhook();
                  if (!res.ok) throw new Error((isFr ? "Échec du test" : "Test failed") + " (HTTP " + res.status_code + ")");
                  notify("Webhook OK");
                } catch (err) {
                  notify(err instanceof Error ? err.message : "Error", "error");
                }
              }}
            >
              Test Webhook
            </Button>
            <Button type="submit" disabled={savePrefs.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Card>

      {/* Home Assistant Read-Only Sensor */}
      <Card className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-editorial text-xl font-semibold flex items-center gap-2">
            <Home className="w-5 h-5 shrink-0" style={{ color: "var(--accent-primary)" }} />
            Home Assistant
          </h2>
          <Button size="sm" variant="secondary" onClick={() => haTokenMutation.mutate()}>
            <Key className="w-3.5 h-3.5" />
            {isFr ? "Générer un jeton" : "Generate token"}
          </Button>
        </div>
        <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
          {isFr
            ? "Endpoint en lecture seule pour afficher votre café du moment, stock restant, tasses du jour et rappels d'entretien dans Home Assistant. BaristApp n'automatise jamais l'allumage électrique d'une machine à café."
            : "Read-only sensor endpoint to display current coffee, remaining stock, shots today, and due maintenance in Home Assistant. BaristApp never automates espresso machine power switching."}
        </p>
        <ConfirmModal request={confirmation} onClose={() => setConfirmation(null)} />
        {(prefs?.has_ha_token || generatedHaToken) && (
          <Button size="sm" className="self-start" variant="secondary" disabled={revokeToken.isPending}
            onClick={() => setConfirmation({
              action: isFr ? "Révoquer le jeton" : "Revoke token",
              message: isFr ? "Home Assistant perdra son accès à BaristApp." : "Home Assistant will lose access to BaristApp.",
              confirm: () => revokeToken.mutate(),
            })}>
            {isFr ? "Révoquer le jeton" : "Revoke token"} {prefs?.ha_token_hint}
          </Button>
        )}
        {generatedHaToken && (
          <pre
            className="text-xs font-telemetry p-3 rounded-xl overflow-x-auto border"
            style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-strong)" }}
          >
{`# configuration.yaml (Home Assistant)
rest:
  - resource: http://<IP-NAS>:8096/api/v1/integrations/home-assistant/summary
    scan_interval: 300
    headers:
      Authorization: "Bearer ${generatedHaToken}"
    sensor:
      - name: "BaristApp Café du moment"
        value_template: "{{ value_json.active_coffee | default('Aucun') }}"
        json_attributes:
          - remaining_weight_g
          - shots_today
          - due_maintenance_count`}
          </pre>
        )}
      </Card>

      {/* Bluetooth Scales Transparent Compatibility Note */}
      <Card className="flex items-start gap-3.5">
        <div
          className="w-10 h-10 rounded-xl grid place-items-center shrink-0"
          style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
        >
          <Bluetooth className="w-5 h-5" />
        </div>
        <div className="flex flex-col gap-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="font-editorial text-lg font-semibold">
              {isFr ? "Balances Bluetooth (étude & contraintes navigateur)" : "Bluetooth Scales (Browser Constraints)"}
            </h2>
            <Badge tone={webBluetoothSupported ? "olive" : "neutral"}>
              {webBluetoothSupported ? "Web Bluetooth API détectée" : "Web Bluetooth non supporté ici"}
            </Badge>
          </div>
          <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Safari sur iOS ne prend pas en charge l'API Web Bluetooth : aucune compatibilité Bluetooth universelle sur iPhone n'est promise sans application compagnon ou passerelle dédiée (ex. ESP32 / Bluefy). Les protocoles étudiés (Decent/Bookoo/Felicita/Acaia) et l'architecture passerelle sont documentés dans docs/INTEGRATIONS.md."
              : "Safari on iOS does not support the Web Bluetooth API; universal iPhone Bluetooth scale support requires a dedicated companion app or bridge. Studied scale protocols and bridge options are documented in docs/INTEGRATIONS.md."}
          </p>
        </div>
      </Card>
    </div>
  );
}
