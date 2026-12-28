import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ArrowRight, Award, Plus, Sliders } from "lucide-react";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/calculations";
import { countLabel } from "@/lib/plural";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { BrewMethod } from "@/lib/types";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  Modal,
  Select,
  Skeleton,
  Textarea,
} from "@/components/ui/Primitives";

export function DialInPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();

  const preselectedCoffee = searchParams.get("coffee") || "";
  const [modalOpen, setModalOpen] = useState(Boolean(preselectedCoffee));

  const [coffeeId, setCoffeeId] = useState(preselectedCoffee);
  const [bagId, setBagId] = useState("");
  const [machineId, setMachineId] = useState("");
  const [grinderId, setGrinderId] = useState("");
  const [method, setMethod] = useState<BrewMethod>("espresso");
  const [doseG, setDoseG] = useState("18");
  const [yieldG, setYieldG] = useState("36");
  const [grindSetting, setGrindSetting] = useState("");
  const [goalNotes, setGoalNotes] = useState("");

  const { data: sessions = [], isLoading } = useQuery({
    queryKey: ["dial-in-sessions"],
    queryFn: () => api.listDialInSessions(),
  });
  const { data: coffees = [] } = useQuery({
    queryKey: ["coffees", "dialin"],
    queryFn: () => api.listCoffees(),
  });
  const { data: machines = [] } = useQuery({
    queryKey: ["machines", false],
    queryFn: () => api.listMachines(false),
  });
  const { data: grinders = [] } = useQuery({
    queryKey: ["grinders", false],
    queryFn: () => api.listGrinders(false),
  });

  const selectedCoffee = coffees.find((c) => c.id === coffeeId);

  const createMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createDialInSession(payload),
    onSuccess: (created) => {
      void queryClient.invalidateQueries({ queryKey: ["dial-in-sessions"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
      setModalOpen(false);
      navigate(`/dial-in/${created.id}`);
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    const defaultMachine = machines.find((m) => m.is_default)?.id ?? machines[0]?.id ?? null;
    const defaultGrinder = grinders.find((g) => g.is_default)?.id ?? grinders[0]?.id ?? null;
    const activeBag = selectedCoffee?.bags.find((b) => b.status === "active")?.id ?? selectedCoffee?.bags[0]?.id ?? null;

    createMutation.mutate({
      coffee_id: coffeeId || null,
      coffee_bag_id: bagId || activeBag,
      machine_id: machineId || defaultMachine,
      grinder_id: grinderId || defaultGrinder,
      method,
      starting_dose_g: doseG ? parseFloat(doseG) : null,
      starting_yield_g: yieldG ? parseFloat(yieldG) : null,
      starting_grind_setting: grindSetting.trim() || null,
      goal_notes: goalNotes.trim() || null,
    });
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">{t("dialIn.title")}</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {t("dialIn.subtitle")}
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="w-4 h-4" />
          {t("dialIn.newSession")}
        </Button>
      </header>

      {isLoading ? (
        <div className="flex flex-col gap-3">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
      ) : sessions.length === 0 ? (
        <EmptyState
          icon={<Sliders className="w-6 h-6" />}
          title={t("dialIn.empty")}
          description={t("dialIn.emptyHint")}
          action={
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="w-4 h-4" />
              {t("dialIn.newSession")}
            </Button>
          }
        />
      ) : (
        <div className="flex flex-col gap-3">
          {sessions.map((s) => (
            <Card
              key={s.id}
              onClick={() => navigate(`/dial-in/${s.id}`)}
              className="flex flex-col sm:flex-row sm:items-center justify-between gap-4"
            >
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2 mb-2">
                  <Badge tone={s.status === "active" ? "olive" : s.status === "completed" ? "warm" : "neutral"}>
                    {t(`dialIn.statuses.${s.status}`)}
                  </Badge>
                  <Badge>{t(`extractions.methods.${s.method}`)}</Badge>
                  {s.reference_extraction_id && (
                    <Badge tone="olive">
                      <Award className="w-3 h-3" />
                      {t("app.reference")}
                    </Badge>
                  )}
                </div>
                <h2 className="font-editorial text-xl font-semibold truncate">
                  {s.coffee_name_snapshot || t("dialIn.title")}
                </h2>
                {s.goal_notes && (
                  <p className="text-sm mt-0.5 line-clamp-1" style={{ color: "var(--text-secondary)" }}>
                    {s.goal_notes}
                  </p>
                )}
                <div className="text-sm font-telemetry mt-1" style={{ color: "var(--text-muted)" }}>
                  {countLabel(isFr, s.steps.length, ["essai", "essais"], ["attempt", "attempts"])} · {new Date(s.started_at).toLocaleDateString(locale)}
                </div>
              </div>
              <span className="inline-flex items-center gap-1 text-sm font-semibold shrink-0" style={{ color: "var(--accent-primary)" }}>
                {s.status === "completed" ? t("today.viewAll") : t("dialIn.resumeSession")}
                <ArrowRight className="w-4 h-4" />
              </span>
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={t("dialIn.newSession")}>
        <form onSubmit={handleCreate} className="flex flex-col gap-3.5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("extractions.fields.coffee")}>
              <Select value={coffeeId} onChange={(e) => setCoffeeId(e.target.value)}>
                <option value="">— {t("app.none")} —</option>
                {coffees.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </Select>
            </Field>
            {selectedCoffee && selectedCoffee.bags.length > 0 && (
              <Field label={t("extractions.fields.bag")}>
                <Select value={bagId} onChange={(e) => setBagId(e.target.value)}>
                  <option value="">—</option>
                  {selectedCoffee.bags.map((b) => (
                    <option key={b.id} value={b.id}>
                      {b.roast_date
                        ? `${isFr ? "Torréfié" : "Roasted"} ${b.roast_date}`
                        : t(`coffees.bagStatuses.${b.status}`)}
                      {b.price != null ? ` · ${formatCurrency(b.price, b.currency, locale)}` : ""}
                    </option>
                  ))}
                </Select>
              </Field>
            )}
            <Field label={t("extractions.fields.method")}>
              <Select value={method} onChange={(e) => setMethod(e.target.value as BrewMethod)}>
                <option value="espresso">{t("extractions.methods.espresso")}</option>
                <option value="ristretto">{t("extractions.methods.ristretto")}</option>
                <option value="lungo">{t("extractions.methods.lungo")}</option>
                <option value="v60">{t("extractions.methods.v60")}</option>
                {(["chemex", "french_press", "cold_brew", "moka"] as const).map((key) => (
                  <option key={key} value={key}>{t(`extractions.methods.${key}`)}</option>
                ))}
                <option value="aeropress">{t("extractions.methods.aeropress")}</option>
              </Select>
            </Field>
            <Field label={t("extractions.fields.grinder")}>
              <Select value={grinderId} onChange={(e) => setGrinderId(e.target.value)}>
                <option value="">— {t("app.default")} —</option>
                {grinders.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.brand} {g.model}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label={t("extractions.fields.machine")}>
              <Select value={machineId} onChange={(e) => setMachineId(e.target.value)}>
                <option value="">— {t("app.default")} —</option>
                {machines.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.brand} {m.model}
                  </option>
                ))}
              </Select>
            </Field>
          </div>

          <div className="pt-2 border-t grid grid-cols-3 gap-2.5" style={{ borderColor: "var(--border-subtle)" }}>
            <Field label={t("extractions.fields.dose")}>
              <Input type="number" step="0.1" value={doseG} onChange={(e) => setDoseG(e.target.value)} className="font-telemetry" />
            </Field>
            <Field label={t("extractions.fields.yield")}>
              <Input type="number" step="0.1" value={yieldG} onChange={(e) => setYieldG(e.target.value)} className="font-telemetry" />
            </Field>
            <Field label={t("extractions.fields.grindSetting")}>
              <Input value={grindSetting} onChange={(e) => setGrindSetting(e.target.value)} className="font-telemetry" placeholder="Ex. 42" />
            </Field>
          </div>

          <Field label={t("dialIn.goalLabel")}>
            <Textarea value={goalNotes} onChange={(e) => setGoalNotes(e.target.value)} placeholder={t("dialIn.goalPlaceholder")} />
          </Field>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setModalOpen(false)}>
              {t("app.cancel")}
            </Button>
            <Button type="submit" disabled={createMutation.isPending}>
              {t("app.save")}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
