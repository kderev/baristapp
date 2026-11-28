import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Check, ChevronRight } from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/app/AuthProvider";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { ExperienceLevel } from "@/lib/types";
import { Button, Card, Field, Input, Select } from "@/components/ui/Primitives";

const GOAL_KEYS = [
  "improve_espresso",
  "understand_parameters",
  "track_coffees",
  "discover_origins",
  "consistency",
];

const ACCESSORY_PRESETS = [
  { name: "Balance 0.1g", category: "scale" },
  { name: "Tamper", category: "tamper" },
  { name: "WDT", category: "wdt" },
  { name: "Puck screen", category: "puck_screen" },
  { name: "Pichet à lait", category: "milk_pitcher" },
  { name: "Filtre à eau", category: "water_filter" },
];

const METHOD_OPTIONS = ["espresso", "v60", "aeropress", "french_press", "chemex", "cold_brew"];
const DRINK_OPTIONS = ["Espresso", "Flat White", "Cappuccino", "Latte", "Americano", "Filtre"];
const AROMA_OPTIONS = ["citrus", "red_fruits", "tropical_fruits", "floral", "chocolate", "nutty", "caramel", "spices"];
const ROAST_OPTIONS = ["light", "light_medium", "medium", "medium_dark", "dark"];

export function OnboardingPage() {
  const { session, refreshAuth } = useAuth();
  const { t, locale } = useI18n();
  const { notify } = useToast();
  const navigate = useNavigate();

  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);

  // Step 1: profile
  const [displayName, setDisplayName] = useState(session?.display_name ?? "");
  const [level, setLevel] = useState<ExperienceLevel>("amateur");
  const [goals, setGoals] = useState<string[]>(["improve_espresso"]);

  // Step 2: equipment (optional)
  const [machineBrand, setMachineBrand] = useState("");
  const [machineModel, setMachineModel] = useState("");
  const [portafilterMm, setPortafilterMm] = useState("");
  const [grinderBrand, setGrinderBrand] = useState("");
  const [grinderModel, setGrinderModel] = useState("");
  const [grinderType, setGrinderType] = useState("manual");
  const [grinderUnit, setGrinderUnit] = useState("clics");
  const [selectedAccessories, setSelectedAccessories] = useState<string[]>([]);

  // Step 3: taste preferences
  const [methods, setMethods] = useState<string[]>(["espresso"]);
  const [drinks, setDrinks] = useState<string[]>(["Espresso"]);
  const [aromas, setAromas] = useState<string[]>([]);
  const [roasts, setRoasts] = useState<string[]>([]);

  const toggleItem = (list: string[], value: string, setter: (next: string[]) => void) => {
    setter(list.includes(value) ? list.filter((x) => x !== value) : [...list, value]);
  };

  const handleFinish = async (skipOptional = false) => {
    setSubmitting(true);
    try {
      const payload: Record<string, unknown> = {
        display_name: displayName.trim() || undefined,
        experience_level: level,
        goals,
        preferred_methods: methods,
        preferred_drinks: drinks,
        aroma_preferences: aromas,
        preferred_roast_levels: roasts,
        locale,
      };

      if (!skipOptional) {
        if (machineBrand.trim() && machineModel.trim()) {
          payload.machine = {
            brand: machineBrand.trim(),
            model: machineModel.trim(),
            machine_type: "espresso_semi_auto",
            portafilter_diameter_mm: portafilterMm ? parseInt(portafilterMm, 10) : null,
          };
        }
        if (grinderBrand.trim() && grinderModel.trim()) {
          payload.grinder = {
            brand: grinderBrand.trim(),
            model: grinderModel.trim(),
            grinder_type: grinderType,
            adjustment_type: grinderType === "manual" ? "stepped" : "stepless",
            adjustment_unit: grinderUnit.trim() || null,
          };
        }
        if (selectedAccessories.length > 0) {
          payload.accessories = ACCESSORY_PRESETS.filter((a) => selectedAccessories.includes(a.category));
        }
      }

      await api.completeOnboarding(payload);
      await refreshAuth();
      navigate("/", { replace: true });
    } catch (err) {
      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-dvh py-8 px-4 safe-top safe-bottom">
      <div className="max-w-xl mx-auto flex flex-col gap-6 animate-enter">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <img src="/icons/icon.svg" alt="BaristApp" className="w-9 h-9 rounded-xl" />
            <span className="font-editorial text-lg font-semibold">BaristApp</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-xs font-telemetry" style={{ color: "var(--text-muted)" }}>
              {t("onboarding.stepOf", { step, total: 4 })}
            </span>
            <button
              type="button"
              onClick={() => handleFinish(true)}
              disabled={submitting}
              className="text-xs font-medium underline underline-offset-4 cursor-pointer"
              style={{ color: "var(--text-secondary)" }}
            >
              {t("app.skip")}
            </button>
          </div>
        </div>

        {/* Subtle progress bar */}
        <div className="h-1.5 w-full rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
          <div
            className="h-full rounded-full transition-all duration-300"
            style={{ width: `${(step / 4) * 100}%`, backgroundColor: "var(--accent-primary)" }}
          />
        </div>

        <Card className="p-6 sm:p-7 flex flex-col gap-5">
          {step === 1 && (
            <>
              <div>
                <h1 className="font-editorial text-2xl font-semibold">{t("onboarding.welcomeTitle")}</h1>
                <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.welcomeSubtitle")}
                </p>
              </div>

              <Field label={t("onboarding.nameLabel")} htmlFor="onb-name">
                <Input
                  id="onb-name"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  placeholder={t("onboarding.namePlaceholder")}
                />
              </Field>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.levelLabel")}
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {(["beginner", "amateur", "enthusiast", "experienced"] as ExperienceLevel[]).map((lvl) => {
                    const active = level === lvl;
                    return (
                      <button
                        key={lvl}
                        type="button"
                        onClick={() => setLevel(lvl)}
                        className="text-left p-3.5 rounded-xl border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-primary-soft)" : "var(--bg-subtle)",
                          borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                        }}
                      >
                        <div className="text-sm font-semibold">{t(`onboarding.levels.${lvl}`)}</div>
                        <div className="text-xs mt-0.5 leading-snug" style={{ color: "var(--text-secondary)" }}>
                          {t(`onboarding.levels.${lvl}Desc`)}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.goalsLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {GOAL_KEYS.map((g) => {
                    const active = goals.includes(g);
                    return (
                      <button
                        key={g}
                        type="button"
                        onClick={() => toggleItem(goals, g, setGoals)}
                        className="px-3 py-2 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                        }}
                      >
                        {t(`onboarding.goals.${g}`)}
                      </button>
                    );
                  })}
                </div>
              </div>
            </>
          )}

          {step === 2 && (
            <>
              <div>
                <h1 className="font-editorial text-2xl font-semibold">{t("onboarding.equipmentTitle")}</h1>
                <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.equipmentSubtitle")}
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                <Field label={t("onboarding.machineBrand")} hint={t("app.optional")}>
                  <Input
                    value={machineBrand}
                    onChange={(e) => setMachineBrand(e.target.value)}
                    placeholder="Ex. De'Longhi, Sage, Profitec..."
                  />
                </Field>
                <Field label={t("onboarding.machineModel")} hint={t("app.optional")}>
                  <Input
                    value={machineModel}
                    onChange={(e) => setMachineModel(e.target.value)}
                    placeholder="Ex. La Specialista Arte EC9155"
                  />
                </Field>
                <Field label={t("onboarding.portafilterMm")} hint={t("app.optional")}>
                  <Input
                    type="number"
                    min={30}
                    max={100}
                    value={portafilterMm}
                    onChange={(e) => setPortafilterMm(e.target.value)}
                    placeholder="51, 54 ou 58"
                  />
                </Field>
              </div>

              <div className="pt-3 border-t grid grid-cols-1 sm:grid-cols-2 gap-3.5" style={{ borderColor: "var(--border-subtle)" }}>
                <Field label={t("onboarding.grinderBrand")} hint={t("app.optional")}>
                  <Input
                    value={grinderBrand}
                    onChange={(e) => setGrinderBrand(e.target.value)}
                    placeholder="Ex. Kingrinder, DF, Baratza..."
                  />
                </Field>
                <Field label={t("onboarding.grinderModel")} hint={t("app.optional")}>
                  <Input
                    value={grinderModel}
                    onChange={(e) => setGrinderModel(e.target.value)}
                    placeholder="Ex. K2, DF54, Niche Zero"
                  />
                </Field>
                <Field label={t("onboarding.grinderType")}>
                  <Select value={grinderType} onChange={(e) => setGrinderType(e.target.value)}>
                    <option value="manual">{t("equipment.grinderTypes.manual")}</option>
                    <option value="electric_single_dose">{t("equipment.grinderTypes.electric_single_dose")}</option>
                    <option value="electric_hopper">{t("equipment.grinderTypes.electric_hopper")}</option>
                    <option value="integrated">{t("equipment.grinderTypes.integrated")}</option>
                  </Select>
                </Field>
                <Field label={t("onboarding.grinderUnit")}>
                  <Input
                    value={grinderUnit}
                    onChange={(e) => setGrinderUnit(e.target.value)}
                    placeholder="clics / dial"
                  />
                </Field>
              </div>

              <div className="pt-3 border-t flex flex-col gap-2" style={{ borderColor: "var(--border-subtle)" }}>
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.accessoriesLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {ACCESSORY_PRESETS.map((acc) => {
                    const active = selectedAccessories.includes(acc.category);
                    return (
                      <button
                        key={acc.category}
                        type="button"
                        onClick={() => toggleItem(selectedAccessories, acc.category, setSelectedAccessories)}
                        className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                        }}
                      >
                        {t(`equipment.accessoryCategories.${acc.category}`)}
                      </button>
                    );
                  })}
                </div>
              </div>
            </>
          )}

          {step === 3 && (
            <>
              <div>
                <h1 className="font-editorial text-2xl font-semibold">{t("onboarding.tasteTitle")}</h1>
                <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.tasteSubtitle")}
                </p>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.methodsLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {METHOD_OPTIONS.map((m) => {
                    const active = methods.includes(m);
                    return (
                      <button
                        key={m}
                        type="button"
                        onClick={() => toggleItem(methods, m, setMethods)}
                        className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                        }}
                      >
                        {t(`extractions.methods.${m}`)}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.drinksLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {DRINK_OPTIONS.map((d) => {
                    const active = drinks.includes(d);
                    return (
                      <button
                        key={d}
                        type="button"
                        onClick={() => toggleItem(drinks, d, setDrinks)}
                        className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-warm)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-warm)" : "var(--border-subtle)",
                        }}
                      >
                        {d}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.aromasLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {AROMA_OPTIONS.map((a) => {
                    const active = aromas.includes(a);
                    return (
                      <button
                        key={a}
                        type="button"
                        onClick={() => toggleItem(aromas, a, setAromas)}
                        className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-primary)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-primary)" : "var(--border-subtle)",
                        }}
                      >
                        {t(`tasting.aromaCategories.${a}`)}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                  {t("onboarding.roastLabel")}
                </span>
                <div className="flex flex-wrap gap-2">
                  {ROAST_OPTIONS.map((r) => {
                    const active = roasts.includes(r);
                    return (
                      <button
                        key={r}
                        type="button"
                        onClick={() => toggleItem(roasts, r, setRoasts)}
                        className="px-3 py-1.5 rounded-xl text-xs font-medium border cursor-pointer"
                        style={{
                          backgroundColor: active ? "var(--accent-warm)" : "var(--bg-subtle)",
                          color: active ? "var(--accent-primary-fg)" : "var(--text-primary)",
                          borderColor: active ? "var(--accent-warm)" : "var(--border-subtle)",
                        }}
                      >
                        {t(`coffees.roastLevels.${r}`)}
                      </button>
                    );
                  })}
                </div>
              </div>
            </>
          )}

          {step === 4 && (
            <div className="py-4 text-center flex flex-col items-center gap-3">
              <div
                className="w-14 h-14 rounded-2xl grid place-items-center text-white"
                style={{ backgroundColor: "var(--accent-primary)" }}
              >
                <Check className="w-7 h-7" />
              </div>
              <h1 className="font-editorial text-2xl font-semibold">{t("onboarding.readyTitle")}</h1>
              <p className="text-sm max-w-sm" style={{ color: "var(--text-secondary)" }}>
                {t("onboarding.readySubtitle")}
              </p>
              <div
                className="w-full text-left rounded-xl p-4 mt-2 text-xs flex flex-col gap-1.5 border"
                style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
              >
                <div>
                  <strong>{t("onboarding.levelLabel")}:</strong> {t(`onboarding.levels.${level}`)}
                </div>
                {machineBrand && machineModel && (
                  <div>
                    <strong>{t("equipment.machines")}:</strong> {machineBrand} {machineModel}
                    {portafilterMm ? ` (${portafilterMm} mm)` : ""}
                  </div>
                )}
                {grinderBrand && grinderModel && (
                  <div>
                    <strong>{t("equipment.grinders")}:</strong> {grinderBrand} {grinderModel}
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="flex items-center justify-between gap-3 pt-4 border-t" style={{ borderColor: "var(--border-subtle)" }}>
            {step > 1 ? (
              <Button variant="secondary" onClick={() => setStep((s) => s - 1)}>
                {t("app.back")}
              </Button>
            ) : (
              <div />
            )}

            {step < 4 ? (
              <Button onClick={() => setStep((s) => s + 1)}>
                {t("app.next")}
                <ChevronRight className="w-4 h-4" />
              </Button>
            ) : (
              <Button size="lg" onClick={() => handleFinish(false)} disabled={submitting}>
                {submitting ? t("app.saving") : t("app.finish")}
              </Button>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
