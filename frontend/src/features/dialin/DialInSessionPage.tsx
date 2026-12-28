import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Award, Check, Pause, Play, Plus, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { formatBrewRatio } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { AcidityQuality, BitternessQuality, MouthfeelType, TimerConvention } from "@/lib/types";
import {
  Badge,
  Button,
  Card,
  Field,
  Input,
  Select,
  Skeleton,
  Textarea,
  Rating,
  Stat,
  useConfirm,
} from "@/components/ui/Primitives";
import { ExtractionTimer } from "@/components/timer/ExtractionTimer";
import { RecommendationCard } from "@/components/recommendations/RecommendationCard";

export function DialInSessionPage() {
  const { id = "" } = useParams();
  const { t } = useI18n();
  const { notify } = useToast();
  const [askDelete, confirmDialog] = useConfirm();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [showStepForm, setShowStepForm] = useState(false);
  const [variableChanged, setVariableChanged] = useState("grind_setting");
  const [changeNotes, setChangeNotes] = useState("");
  const [doseG, setDoseG] = useState("");
  const [yieldG, setYieldG] = useState("");
  const [durationS, setDurationS] = useState("");
  const [grindSetting, setGrindSetting] = useState("");
  const [timerConv, setTimerConv] = useState<TimerConvention>("pump_start");
  const [overallRating, setOverallRating] = useState<string>("7.5");
  const [acidityQuality, setAcidityQuality] = useState<AcidityQuality | "">("");
  const [bitternessQuality, setBitternessQuality] = useState<BitternessQuality | "">("");
  const [mouthfeel, setMouthfeel] = useState<MouthfeelType | "">("");
  const [tastingNotes, setTastingNotes] = useState("");

  const { data: session, isLoading, error } = useQuery({
    queryKey: ["dial-in-session", id],
    queryFn: () => api.getDialInSession(id),
    enabled: Boolean(id),
  });

  // Pre-fill next step from previous step or session baseline only when step form is closed
  useEffect(() => {
    if (!session || showStepForm) return;
    const lastExt = session.steps.length > 0 ? session.steps[session.steps.length - 1].extraction : null;
    if (lastExt) {
      setDoseG(lastExt.dose_g != null ? String(lastExt.dose_g) : "");
      setYieldG(lastExt.yield_g != null ? String(lastExt.yield_g) : "");
      setGrindSetting(lastExt.grind_setting ?? "");
      setTimerConv(lastExt.timer_convention);
    } else {
      setDoseG(session.starting_dose_g != null ? String(session.starting_dose_g) : "");
      setYieldG(session.starting_yield_g != null ? String(session.starting_yield_g) : "");
      setGrindSetting(session.starting_grind_setting ?? "");
    }
    if (session.latest_recommendation) {
      const v = session.latest_recommendation.variable_to_change;
      if (v.startsWith("grind_")) setVariableChanged("grind_setting");
      else if (v === "yield_longer" || v === "yield_shorter") setVariableChanged("yield_g");
      else if (v.startsWith("steep_")) setVariableChanged("duration_s");
      else if (v.startsWith("temperature_")) setVariableChanged("temperature");
      else if (v === "puck_prep") setVariableChanged("puck_prep");
    }
  }, [session, showStepForm]);

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["dial-in-session", id] });
    void queryClient.invalidateQueries({ queryKey: ["dial-in-sessions"] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    void queryClient.invalidateQueries({ queryKey: ["extractions"] });
    void queryClient.invalidateQueries({ queryKey: ["coffees"] });
  };

  const addStepMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.addDialInStep(id, payload),
    onSuccess: () => {
      invalidate();
      setShowStepForm(false);
      setChangeNotes("");
      setDurationS("");
      setAcidityQuality("");
      setBitternessQuality("");
      setMouthfeel("");
      setTastingNotes("");
      notify(t("dialIn.addStep"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const updateSessionMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.updateDialInSession(id, payload),
    onSuccess: (_res, vars) => {
      invalidate();
      if (vars.reference_extraction_id) {
        notify(t("dialIn.referenceValidated"));
      }
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteSessionMutation = useMutation({
    mutationFn: () => api.deleteDialInSession(id),
    onSuccess: () => {
      invalidate();
      navigate("/dial-in");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  if (isLoading) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-8 w-44" />
        <Skeleton className="h-44 w-full" />
      </div>
    );
  }

  if (error || !session) {
    return (
      <Card>
        <p className="text-sm" style={{ color: "var(--danger)" }}>
          {error instanceof Error ? error.message : t("app.errorGeneric")}
        </p>
        <Button variant="secondary" size="sm" className="mt-3" onClick={() => navigate("/dial-in")}>
          {t("app.back")}
        </Button>
      </Card>
    );
  }

  const handleAddStep = (e: React.FormEvent) => {
    e.preventDefault();
    addStepMutation.mutate({
      variable_changed: session.steps.length === 0 ? "baseline" : variableChanged,
      change_notes: changeNotes.trim() || null,
      extraction: {
        method: session.method,
        dose_g: doseG !== "" ? parseFloat(doseG) : null,
        yield_g: yieldG !== "" ? parseFloat(yieldG) : null,
        duration_s: durationS !== "" ? parseFloat(durationS) : null,
        grind_setting: grindSetting.trim() || null,
        timer_convention: timerConv,
        tasting: {
          overall_rating: overallRating !== "" ? parseFloat(overallRating) : null,
          acidity_quality: acidityQuality || null,
          bitterness_quality: bitternessQuality || null,
          mouthfeel: mouthfeel || null,
          tasting_notes: tastingNotes.trim() || null,
          aromas: [],
        },
      },
    });
  };

  const variableLabels: Record<string, string> = {
    grind_setting: t("extractions.fields.grindSetting"),
    yield_g: t("extractions.fields.yield"),
    dose_g: t("extractions.fields.dose"),
    duration_s: t("extractions.fields.duration"),
    puck_prep: t("recommendations.variables.puck_prep"),
    temperature: t("extractions.fields.temperature"),
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Link
          to="/dial-in"
          className="inline-flex items-center gap-1.5 text-sm font-medium hover:underline"
          style={{ color: "var(--text-secondary)" }}
        >
          <ArrowLeft className="w-4 h-4" />
          {t("dialIn.title")}
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          {session.status === "active" && (
            <Button
              size="sm"
              variant="secondary"
              onClick={() => updateSessionMutation.mutate({ status: "paused" })}
            >
              <Pause className="max-sm:hidden w-3.5 h-3.5" />
              {t("dialIn.pauseSession")}
            </Button>
          )}
          {session.status === "paused" && (
            <Button
              size="sm"
              variant="secondary"
              onClick={() => updateSessionMutation.mutate({ status: "active" })}
            >
              <Play className="max-sm:hidden w-3.5 h-3.5" />
              {t("dialIn.resumeSession")}
            </Button>
          )}
          {session.status !== "completed" && (
            <Button
              size="sm"
              onClick={() => updateSessionMutation.mutate({ status: "completed" })}
            >
              <Check className="max-sm:hidden w-3.5 h-3.5" />
              {t("dialIn.completeSession")}
            </Button>
          )}
        </div>
      </div>

      {/* Session header card */}
      <Card className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <Badge tone={session.status === "active" ? "olive" : session.status === "completed" ? "warm" : "neutral"}>
            {t(`dialIn.statuses.${session.status}`)}
          </Badge>
          <Badge>{t(`extractions.methods.${session.method}`)}</Badge>
        </div>
        <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">
          {session.coffee_name_snapshot || t("dialIn.title")}
        </h1>
        {session.goal_notes && (
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            {session.goal_notes}
          </p>
        )}
        <div className="text-sm font-telemetry flex flex-wrap gap-3 pt-2 border-t" style={{ borderColor: "var(--border-subtle)", color: "var(--text-muted)" }}>
          <span>
            {t("dialIn.baseline")}: {session.starting_dose_g ?? "—"} → {session.starting_yield_g ?? "—"} g
            {session.starting_grind_setting ? ` · ${t("extractions.fields.grindSetting").toLowerCase()} ${session.starting_grind_setting}` : ""}
          </span>
        </div>
      </Card>

      {/* Latest deterministic recommendation */}
      {session.latest_recommendation && (
        <RecommendationCard recommendation={session.latest_recommendation} />
      )}

      {/* Action CTA to log next attempt */}
      {session.status !== "completed" && !showStepForm && (
        <Button size="lg" onClick={() => setShowStepForm(true)} className="w-full">
          <Plus className="w-4 h-4" />
          {t("dialIn.addStep")} (#{session.steps.length + 1})
        </Button>
      )}

      {/* Inline next-step logging form */}
      {showStepForm && (
        <div className="flex flex-col gap-4">
          <ExtractionTimer
            convention={timerConv}
            onConventionChange={setTimerConv}
            onApplyDuration={(sec) => setDurationS(String(sec))}
          />
          <Card>
            <h2 className="font-editorial text-xl font-semibold mb-4">
              {t("dialIn.addStep")} (#{session.steps.length + 1})
            </h2>
            <form onSubmit={handleAddStep} className="flex flex-col gap-4">
              {session.steps.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                  <Field label={t("dialIn.variableChanged")}>
                    <Select value={variableChanged} onChange={(e) => setVariableChanged(e.target.value)}>
                      <option value="grind_setting">{t("extractions.fields.grindSetting")}</option>
                      <option value="yield_g">{t("extractions.fields.yield")}</option>
                      <option value="dose_g">{t("extractions.fields.dose")}</option>
                      <option value="duration_s">{t("extractions.fields.duration")}</option>
                      <option value="puck_prep">{t("recommendations.variables.puck_prep")}</option>
                      <option value="temperature">{t("extractions.fields.temperature")}</option>
                    </Select>
                  </Field>
                  <Field label={t("dialIn.changeNotes")}>
                    <Input
                      value={changeNotes}
                      onChange={(e) => setChangeNotes(e.target.value)}
                      placeholder="Ex. -2 clics sur le K2"
                    />
                  </Field>
                </div>
              )}

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <Field label={t("extractions.fields.dose")}>
                  <Input type="number" step="0.1" value={doseG} onChange={(e) => setDoseG(e.target.value)} className="font-telemetry" />
                </Field>
                <Field label={t("extractions.fields.yield")}>
                  <Input type="number" step="0.1" value={yieldG} onChange={(e) => setYieldG(e.target.value)} className="font-telemetry" />
                </Field>
                <Field label={t("extractions.fields.duration")}>
                  <Input type="number" step="0.1" value={durationS} onChange={(e) => setDurationS(e.target.value)} className="font-telemetry" />
                </Field>
                <Field label={t("extractions.fields.grindSetting")}>
                  <Input value={grindSetting} onChange={(e) => setGrindSetting(e.target.value)} className="font-telemetry" />
                </Field>
              </div>

              <div className="pt-3 border-t grid grid-cols-1 sm:grid-cols-2 gap-3.5" style={{ borderColor: "var(--border-subtle)" }}>
                <Field label={`${t("tasting.overallRating")} (${overallRating}/10)`}>
                  <input
                    type="range"
                    min={0}
                    max={10}
                    step={0.5}
                    value={overallRating}
                    onChange={(e) => setOverallRating(e.target.value)}
                    className="w-full accent-[var(--accent-warm)] h-2 mt-2"
                  />
                </Field>
                <Field label={t("tasting.acidity")}>
                  <Select value={acidityQuality} onChange={(e) => setAcidityQuality(e.target.value as AcidityQuality | "")}>
                    <option value="">{t("app.optional")}</option>
                    <option value="pleasant_fruity">{t("tasting.acidityQualities.pleasant_fruity")}</option>
                    <option value="balanced">{t("tasting.acidityQualities.balanced")}</option>
                    <option value="unpleasant_sharp">{t("tasting.acidityQualities.unpleasant_sharp")}</option>
                  </Select>
                </Field>
                <Field label={t("tasting.bitterness")}>
                  <Select value={bitternessQuality} onChange={(e) => setBitternessQuality(e.target.value as BitternessQuality | "")}>
                    <option value="">{t("app.optional")}</option>
                    <option value="pleasant_cocoa">{t("tasting.bitternessQualities.pleasant_cocoa")}</option>
                    <option value="balanced">{t("tasting.bitternessQualities.balanced")}</option>
                    <option value="excessive_harsh">{t("tasting.bitternessQualities.excessive_harsh")}</option>
                  </Select>
                </Field>
                <Field label={t("tasting.mouthfeel")}>
                  <Select value={mouthfeel} onChange={(e) => setMouthfeel(e.target.value as MouthfeelType | "")}>
                    <option value="">{t("app.optional")}</option>
                    <option value="watery">{t("tasting.mouthfeelTypes.watery")}</option>
                    <option value="silky">{t("tasting.mouthfeelTypes.silky")}</option>
                    <option value="creamy">{t("tasting.mouthfeelTypes.creamy")}</option>
                    <option value="syrupy">{t("tasting.mouthfeelTypes.syrupy")}</option>
                    <option value="astringent_dry">{t("tasting.mouthfeelTypes.astringent_dry")}</option>
                  </Select>
                </Field>
              </div>

              <Field label={t("tasting.notes")}>
                <Textarea value={tastingNotes} onChange={(e) => setTastingNotes(e.target.value)} />
              </Field>

              <div className="flex justify-end gap-2">
                <Button variant="secondary" onClick={() => setShowStepForm(false)}>
                  {t("app.cancel")}
                </Button>
                <Button type="submit" disabled={addStepMutation.isPending}>
                  {addStepMutation.isPending ? t("app.saving") : t("app.save")}
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}

      {/* Progression timeline & visual score bars */}
      <section className="flex flex-col gap-3">
        <h2 className="font-editorial text-xl font-semibold">{t("dialIn.iterations")}</h2>
        {session.steps.length === 0 ? (
          <Card className="text-sm" style={{ color: "var(--text-secondary)" }}>
            {t("dialIn.noSteps")}
          </Card>
        ) : (
          <div className="flex flex-col gap-3">
            {session.steps.map((step) => {
              const ext = step.extraction;
              const rating = ext?.tasting?.overall_rating ?? null;
              const isRef = Boolean(ext && session.reference_extraction_id === ext.id);
              return (
                <Card key={step.id} className="flex flex-col gap-4">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge tone="neutral">#{step.step_number}</Badge>
                      {step.variable_changed && step.variable_changed !== "baseline" && (
                        <Badge tone="warm">{variableLabels[step.variable_changed] ?? step.variable_changed}</Badge>
                      )}
                      {isRef && (
                        <Badge tone="olive">
                          <Award className="w-3 h-3" />
                          {t("app.reference")}
                        </Badge>
                      )}
                    </div>
                    {rating != null && <Rating value={rating} outOf />}
                  </div>

                  {step.change_notes && (
                    <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
                      {step.change_notes}
                    </p>
                  )}

                  {ext && (
                    <>
                      <div className="grid grid-cols-3 sm:grid-cols-5 gap-x-4 gap-y-3">
                        <Stat label={t("extractions.fields.dose").split(" ")[0]} value={ext.dose_g != null ? `${ext.dose_g} g` : "—"} />
                        <Stat label={t("extractions.fields.yield").split(" ")[0]} value={ext.yield_g != null ? `${ext.yield_g} g` : "—"} />
                        <Stat label={t("extractions.fields.duration").split(" ")[0]} value={ext.duration_s != null ? `${ext.duration_s} s` : "—"} />
                        <Stat label={t("extractions.computed.ratio")} value={formatBrewRatio(ext.brew_ratio)} />
                        <Stat label={t("extractions.fields.grindSetting")} value={ext.grind_setting ?? "—"} />
                      </div>

                      {!isRef && (
                        <div className="flex">
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() =>
                              updateSessionMutation.mutate({
                                reference_extraction_id: ext.id,
                                status: "completed",
                              })
                            }
                          >
                            <Award className="w-3.5 h-3.5" />
                            {t("dialIn.validateReference")}
                          </Button>
                        </div>
                      )}
                    </>
                  )}
                </Card>
              );
            })}
          </div>
        )}
      </section>

      <div className="flex justify-end">
        <Button
          size="sm"
          variant="ghost"
          onClick={() => {
            askDelete(() => deleteSessionMutation.mutate());
          }}
        >
          <Trash2 className="w-4 h-4" />
          {t("app.delete")}
        </Button>
      </div>
      {confirmDialog}
    </div>
  );
}
