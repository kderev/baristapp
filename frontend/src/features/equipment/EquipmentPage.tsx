import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Archive, ArrowRightLeft, History, Plus, RotateCcw, Star, Trash2, Wrench } from "lucide-react";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type {
  AccessoryCategory,
  AdjustmentType,
  BurrType,
  Grinder,
  GrinderType,
  MachineType,
} from "@/lib/types";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  Modal,
  Select,
  Textarea,
} from "@/components/ui/Primitives";
import { GrinderTransitionModal } from "./GrinderTransitionModal";

export function EquipmentPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [tab, setTab] = useState<"machines" | "grinders" | "accessories">("machines");
  const [showArchived, setShowArchived] = useState(false);

  const [machineModal, setMachineModal] = useState(false);
  const [grinderModal, setGrinderModal] = useState(false);
  const [transitionModal, setTransitionModal] = useState(false);
  const [accessoryModal, setAccessoryModal] = useState(false);
  const [historyGrinder, setHistoryGrinder] = useState<Grinder | null>(null);

  // Machine form
  const [mBrand, setMBrand] = useState("");
  const [mModel, setMModel] = useState("");
  const [mType, setMType] = useState<MachineType>("espresso_semi_auto");
  const [mPortafilter, setMPortafilter] = useState("");
  const [mBaskets, setMBaskets] = useState("");
  const [mTemps, setMTemps] = useState("");
  const [mPreinfusion, setMPreinfusion] = useState(false);
  const [mDocsUrl, setMDocsUrl] = useState("");
  const [mPrice, setMPrice] = useState("");
  const [mNotes, setMNotes] = useState("");
  const [mDefault, setMDefault] = useState(true);

  // Grinder form
  const [gBrand, setGBrand] = useState("");
  const [gModel, setGModel] = useState("");
  const [gType, setGType] = useState<GrinderType>("manual");
  const [gBurrType, setGBurrType] = useState<BurrType | "">("");
  const [gBurrMm, setGBurrMm] = useState("");
  const [gAdjType, setGAdjType] = useState<AdjustmentType | "">("stepped");
  const [gUnit, setGUnit] = useState("clics");
  const [gZeroRef, setGZeroRef] = useState("");
  const [gPrice, setGPrice] = useState("");
  const [gNotes, setGNotes] = useState("");
  const [gDefault, setGDefault] = useState(true);

  // Accessory form
  const [aName, setAName] = useState("");
  const [aCat, setACat] = useState<AccessoryCategory>("scale");
  const [aBrand, setABrand] = useState("");
  const [aPrice, setAPrice] = useState("");
  const [aSpecs, setASpecs] = useState("");

  const { data: machines = [] } = useQuery({
    queryKey: ["machines", showArchived],
    queryFn: () => api.listMachines(showArchived),
  });
  const { data: grinders = [] } = useQuery({
    queryKey: ["grinders", showArchived],
    queryFn: () => api.listGrinders(showArchived),
  });
  const { data: accessories = [] } = useQuery({
    queryKey: ["accessories", showArchived],
    queryFn: () => api.listAccessories(showArchived),
  });

  const { data: grinderHistory = [] } = useQuery({
    queryKey: ["grinder-history", historyGrinder?.id],
    queryFn: () => api.getGrinderHistory(historyGrinder!.id),
    enabled: Boolean(historyGrinder),
  });

  const invalidateAll = () => {
    void queryClient.invalidateQueries({ queryKey: ["machines"] });
    void queryClient.invalidateQueries({ queryKey: ["grinders"] });
    void queryClient.invalidateQueries({ queryKey: ["accessories"] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-expenses"] });
  };

  const createMachine = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createMachine(payload),
    onSuccess: () => {
      invalidateAll();
      setMachineModal(false);
      setMBrand("");
      setMModel("");
      setMPortafilter("");
      setMBaskets("");
      setMTemps("");
      setMDocsUrl("");
      setMPrice("");
      setMNotes("");
      notify(t("equipment.addMachine"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const createGrinder = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createGrinder(payload),
    onSuccess: () => {
      invalidateAll();
      setGrinderModal(false);
      setGBrand("");
      setGModel("");
      setGBurrMm("");
      setGZeroRef("");
      setGPrice("");
      setGNotes("");
      notify(t("equipment.addGrinder"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const createAccessory = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createAccessory(payload),
    onSuccess: () => {
      invalidateAll();
      setAccessoryModal(false);
      setAName("");
      setABrand("");
      setAPrice("");
      setASpecs("");
      notify(t("equipment.addAccessory"));
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleMachineSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createMachine.mutate({
      brand: mBrand.trim(),
      model: mModel.trim(),
      machine_type: mType,
      portafilter_diameter_mm: mPortafilter ? parseInt(mPortafilter, 10) : null,
      compatible_baskets: mBaskets
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      temperature_options: mTemps
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      has_preinfusion: mPreinfusion,
      purchase_price: mPrice !== "" ? parseFloat(mPrice) : null,
      official_docs_url: mDocsUrl.trim() || null,
      technical_notes: mNotes.trim() || null,
      is_default: mDefault,
    });
  };

  const handleGrinderSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createGrinder.mutate({
      brand: gBrand.trim(),
      model: gModel.trim(),
      grinder_type: gType,
      burr_type: gBurrType || null,
      burr_diameter_mm: gBurrMm ? parseFloat(gBurrMm) : null,
      adjustment_type: gAdjType || null,
      adjustment_unit: gUnit.trim() || null,
      zero_point_reference: gZeroRef.trim() || null,
      purchase_price: gPrice !== "" ? parseFloat(gPrice) : null,
      notes: gNotes.trim() || null,
      is_default: gDefault,
    });
  };

  const handleAccessorySubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createAccessory.mutate({
      name: aName.trim(),
      category: aCat,
      brand: aBrand.trim() || null,
      purchase_price: aPrice !== "" ? parseFloat(aPrice) : null,
      specs: aSpecs.trim() || null,
    });
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">{t("equipment.title")}</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {t("equipment.subtitle")}
          </p>
        </div>
        <Button
          onClick={() =>
            tab === "machines"
              ? setMachineModal(true)
              : tab === "grinders"
                ? setGrinderModal(true)
                : setAccessoryModal(true)
          }
        >
          <Plus className="w-4 h-4" />
          {tab === "machines"
            ? t("equipment.addMachine")
            : tab === "grinders"
              ? t("equipment.addGrinder")
              : t("equipment.addAccessory")}
        </Button>
      </header>

      {/* Tabs + archived filter */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div
          className="inline-flex rounded-xl p-1 border text-sm font-medium"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          {(["machines", "grinders", "accessories"] as const).map((key) => (
            <button
              key={key}
              type="button"
              onClick={() => setTab(key)}
              className="px-3.5 py-2 rounded-lg cursor-pointer"
              style={
                tab === key
                  ? { backgroundColor: "var(--accent-primary)", color: "var(--accent-primary-fg)" }
                  : { color: "var(--text-secondary)" }
              }
            >
              {t(`equipment.${key}`)}
            </button>
          ))}
        </div>

        <label className="inline-flex items-center gap-2 text-xs cursor-pointer" style={{ color: "var(--text-secondary)" }}>
          <input
            type="checkbox"
            checked={showArchived}
            onChange={(e) => setShowArchived(e.target.checked)}
            className="accent-[var(--accent-primary)]"
          />
          {t("equipment.showArchived")}
        </label>
      </div>

      {/* Machines */}
      {tab === "machines" && (
        machines.length === 0 ? (
          <EmptyState
            icon={<Wrench className="w-6 h-6" />}
            title={t("equipment.emptyMachines")}
            description={t("equipment.subtitle")}
            action={
              <Button onClick={() => setMachineModal(true)}>
                <Plus className="w-4 h-4" />
                {t("equipment.addMachine")}
              </Button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {machines.map((m) => (
              <Card key={m.id} className="flex flex-col gap-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-1.5 mb-1">
                      <Badge>{t(`equipment.machineTypes.${m.machine_type}`)}</Badge>
                      {m.is_default && <Badge tone="olive">{t("app.default")}</Badge>}
                      {m.is_archived && <Badge tone="danger">{t("app.archive")}</Badge>}
                    </div>
                    <h2 className="font-editorial text-xl font-semibold">
                      {m.brand} {m.model}
                    </h2>
                  </div>
                </div>

                <div className="text-xs flex flex-wrap gap-2 font-telemetry" style={{ color: "var(--text-secondary)" }}>
                  {m.portafilter_diameter_mm && <span>Porte-filtre {m.portafilter_diameter_mm} mm</span>}
                  {m.has_preinfusion && <span>· {isFr ? "Préinfusion" : "Pre-infusion"}</span>}
                  {m.purchase_price != null && (
                    <span style={{ color: "var(--accent-warm)" }}>
                      · {formatCurrency(m.purchase_price, m.purchase_currency || "EUR", locale)}
                    </span>
                  )}
                </div>
                {m.technical_notes && (
                  <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                    {m.technical_notes}
                  </p>
                )}

                <div className="flex flex-wrap items-center gap-1.5 pt-2 mt-auto border-t" style={{ borderColor: "var(--border-subtle)" }}>
                  {!m.is_default && !m.is_archived && (
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={async () => {
                        try {
                          await api.updateMachine(m.id, { is_default: true });
                          invalidateAll();
                        } catch (err) {
                          notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                        }
                      }}
                    >
                      <Star className="w-3.5 h-3.5" />
                      {t("app.default")}
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={async () => {
                      try {
                        await api.updateMachine(m.id, { is_archived: !m.is_archived });
                        invalidateAll();
                      } catch (err) {
                        notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                      }
                    }}
                  >
                    {m.is_archived ? <RotateCcw className="w-3.5 h-3.5" /> : <Archive className="w-3.5 h-3.5" />}
                    {m.is_archived ? t("app.restore") : t("app.archive")}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={async () => {
                      if (!window.confirm(t("app.confirmDelete"))) return;
                      try {
                        await api.deleteMachine(m.id);
                        invalidateAll();
                      } catch (err) {
                        notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                      }
                    }}
                    aria-label={t("app.delete")}
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )
      )}

      {/* Grinders */}
      {tab === "grinders" && (
        <div className="flex flex-col gap-4">
          <div
            className="rounded-2xl px-4 py-3 text-xs border flex flex-wrap items-center justify-between gap-3"
            style={{
              backgroundColor: "var(--bg-subtle)",
              borderColor: "var(--border-subtle)",
              color: "var(--text-secondary)",
            }}
          >
            <span className="flex-1 min-w-52">{t("equipment.grinderNotice")}</span>
            {grinders.some((g) => !g.is_archived) && (
              <Button size="sm" variant="secondary" onClick={() => setTransitionModal(true)}>
                <ArrowRightLeft className="w-3.5 h-3.5" />
                {isFr ? "Changer de moulin" : "Switch grinder"}
              </Button>
            )}
          </div>

          {grinders.length === 0 ? (
            <EmptyState
              icon={<Wrench className="w-6 h-6" />}
              title={t("equipment.emptyGrinders")}
              description={t("equipment.grinderNotice")}
              action={
                <Button onClick={() => setGrinderModal(true)}>
                  <Plus className="w-4 h-4" />
                  {t("equipment.addGrinder")}
                </Button>
              }
            />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {grinders.map((g) => (
                <Card key={g.id} className="flex flex-col gap-3">
                  <div>
                    <div className="flex items-center gap-1.5 mb-1">
                      <Badge>{t(`equipment.grinderTypes.${g.grinder_type}`)}</Badge>
                      {g.is_default && <Badge tone="olive">{t("app.default")}</Badge>}
                      {g.is_archived && <Badge tone="danger">{t("app.archive")}</Badge>}
                    </div>
                    <h2 className="font-editorial text-xl font-semibold">
                      {g.brand} {g.model}
                    </h2>
                  </div>

                  <div className="text-xs flex flex-wrap gap-2 font-telemetry" style={{ color: "var(--text-secondary)" }}>
                    {g.burr_type && <span>{t(`equipment.burrTypes.${g.burr_type}`)}</span>}
                    {g.burr_diameter_mm && <span>{g.burr_diameter_mm} mm</span>}
                    {g.adjustment_unit && <span>· {g.adjustment_unit}</span>}
                    {g.purchase_price != null && (
                      <span style={{ color: "var(--accent-warm)" }}>
                        · {formatCurrency(g.purchase_price, g.purchase_currency || "EUR", locale)}
                      </span>
                    )}
                  </div>
                  {g.zero_point_reference && (
                    <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                      Zero: {g.zero_point_reference}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center gap-1.5 pt-2 mt-auto border-t" style={{ borderColor: "var(--border-subtle)" }}>
                    <Button size="sm" variant="secondary" onClick={() => setHistoryGrinder(g)}>
                      <History className="w-3.5 h-3.5" />
                      {t("equipment.settingsHistory")}
                    </Button>
                    {!g.is_default && !g.is_archived && (
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={async () => {
                          try {
                            await api.updateGrinder(g.id, { is_default: true });
                            invalidateAll();
                          } catch (err) {
                            notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                          }
                        }}
                      >
                        <Star className="w-3.5 h-3.5" />
                      </Button>
                    )}
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={async () => {
                        try {
                          await api.updateGrinder(g.id, { is_archived: !g.is_archived });
                          invalidateAll();
                        } catch (err) {
                          notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                        }
                      }}
                    >
                      {g.is_archived ? <RotateCcw className="w-3.5 h-3.5" /> : <Archive className="w-3.5 h-3.5" />}
                    </Button>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={async () => {
                        if (!window.confirm(t("app.confirmDelete"))) return;
                        try {
                          await api.deleteGrinder(g.id);
                          invalidateAll();
                        } catch (err) {
                          notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                        }
                      }}
                      aria-label={t("app.delete")}
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Accessories */}
      {tab === "accessories" && (
        accessories.length === 0 ? (
          <EmptyState
            icon={<Wrench className="w-6 h-6" />}
            title={t("equipment.emptyAccessories")}
            description={t("equipment.subtitle")}
            action={
              <Button onClick={() => setAccessoryModal(true)}>
                <Plus className="w-4 h-4" />
                {t("equipment.addAccessory")}
              </Button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {accessories.map((a) => (
              <Card key={a.id} className="p-4 flex items-center justify-between gap-3">
                <div>
                  <Badge>{t(`equipment.accessoryCategories.${a.category}`)}</Badge>
                  <div className="font-semibold mt-1">{a.name}</div>
                  {(a.brand || a.specs || a.purchase_price != null) && (
                    <div className="text-xs mt-0.5 flex flex-wrap gap-1.5" style={{ color: "var(--text-secondary)" }}>
                      <span>{[a.brand, a.specs].filter(Boolean).join(" · ")}</span>
                      {a.purchase_price != null && (
                        <span className="font-telemetry" style={{ color: "var(--accent-warm)" }}>
                          {a.brand || a.specs ? "· " : ""}
                          {formatCurrency(a.purchase_price, a.purchase_currency || "EUR", locale)}
                        </span>
                      )}
                    </div>
                  )}
                </div>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={async () => {
                    if (!window.confirm(t("app.confirmDelete"))) return;
                    try {
                      await api.deleteAccessory(a.id);
                      invalidateAll();
                    } catch (err) {
                      notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error");
                    }
                  }}
                  aria-label={t("app.delete")}
                >
                  <Trash2 className="w-4 h-4" />
                </Button>
              </Card>
            ))}
          </div>
        )
      )}

      {/* Add Machine Modal */}
      <Modal open={machineModal} onClose={() => setMachineModal(false)} title={t("equipment.addMachine")}>
        <form onSubmit={handleMachineSubmit} className="flex flex-col gap-3.5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("equipment.fields.brand")}>
              <Input required value={mBrand} onChange={(e) => setMBrand(e.target.value)} placeholder="De'Longhi" />
            </Field>
            <Field label={t("equipment.fields.model")}>
              <Input required value={mModel} onChange={(e) => setMModel(e.target.value)} placeholder="La Specialista Arte EC9155" />
            </Field>
            <Field label={t("equipment.fields.machineType")}>
              <Select value={mType} onChange={(e) => setMType(e.target.value as MachineType)}>
                <option value="espresso_semi_auto">{t("equipment.machineTypes.espresso_semi_auto")}</option>
                <option value="espresso_manual">{t("equipment.machineTypes.espresso_manual")}</option>
                <option value="espresso_auto">{t("equipment.machineTypes.espresso_auto")}</option>
                <option value="filter">{t("equipment.machineTypes.filter")}</option>
                <option value="other">{t("equipment.machineTypes.other")}</option>
              </Select>
            </Field>
            <Field label={t("equipment.fields.portafilter")}>
              <Input type="number" min={30} max={100} value={mPortafilter} onChange={(e) => setMPortafilter(e.target.value)} placeholder="51" />
            </Field>
          </div>
          <Field label={t("equipment.fields.baskets")}>
            <Input value={mBaskets} onChange={(e) => setMBaskets(e.target.value)} placeholder="Simple, Double non-pressurisé" />
          </Field>
          <Field label={t("equipment.fields.temperatures")}>
            <Input value={mTemps} onChange={(e) => setMTemps(e.target.value)} placeholder="Niveau 1, Niveau 2, Niveau 3" />
          </Field>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("equipment.fields.docsUrl")}>
              <Input type="url" value={mDocsUrl} onChange={(e) => setMDocsUrl(e.target.value)} placeholder="https://..." />
            </Field>
            <Field label={isFr ? "Prix d'achat (optionnel, €)" : "Purchase price (optional, €)"}>
              <Input type="number" step="0.01" min="0" value={mPrice} onChange={(e) => setMPrice(e.target.value)} placeholder="499.00" />
            </Field>
          </div>
          <Field label={t("equipment.fields.notes")}>
            <Textarea value={mNotes} onChange={(e) => setMNotes(e.target.value)} />
          </Field>
          <div className="flex flex-wrap gap-4 text-xs">
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={mPreinfusion} onChange={(e) => setMPreinfusion(e.target.checked)} />
              {t("equipment.fields.preinfusion")}
            </label>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={mDefault} onChange={(e) => setMDefault(e.target.checked)} />
              {t("equipment.fields.isDefault")}
            </label>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setMachineModal(false)}>{t("app.cancel")}</Button>
            <Button type="submit" disabled={createMachine.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Modal>

      {/* Add Grinder Modal */}
      <Modal open={grinderModal} onClose={() => setGrinderModal(false)} title={t("equipment.addGrinder")}>
        <form onSubmit={handleGrinderSubmit} className="flex flex-col gap-3.5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("equipment.fields.brand")}>
              <Input required value={gBrand} onChange={(e) => setGBrand(e.target.value)} placeholder="Kingrinder" />
            </Field>
            <Field label={t("equipment.fields.model")}>
              <Input required value={gModel} onChange={(e) => setGModel(e.target.value)} placeholder="K2 / DF54" />
            </Field>
            <Field label={t("equipment.fields.grinderType")}>
              <Select value={gType} onChange={(e) => setGType(e.target.value as GrinderType)}>
                <option value="manual">{t("equipment.grinderTypes.manual")}</option>
                <option value="electric_single_dose">{t("equipment.grinderTypes.electric_single_dose")}</option>
                <option value="electric_hopper">{t("equipment.grinderTypes.electric_hopper")}</option>
                <option value="integrated">{t("equipment.grinderTypes.integrated")}</option>
              </Select>
            </Field>
            <Field label={t("equipment.fields.burrType")}>
              <Select value={gBurrType} onChange={(e) => setGBurrType(e.target.value as BurrType | "")}>
                <option value="">—</option>
                <option value="conical">{t("equipment.burrTypes.conical")}</option>
                <option value="flat">{t("equipment.burrTypes.flat")}</option>
                <option value="other">{t("equipment.burrTypes.other")}</option>
              </Select>
            </Field>
            <Field label={t("equipment.fields.burrDiameter")}>
              <Input type="number" step="0.5" value={gBurrMm} onChange={(e) => setGBurrMm(e.target.value)} placeholder="48 ou 54" />
            </Field>
            <Field label={t("equipment.fields.adjustmentType")}>
              <Select value={gAdjType} onChange={(e) => setGAdjType(e.target.value as AdjustmentType | "")}>
                <option value="stepped">{t("equipment.adjustmentTypes.stepped")}</option>
                <option value="stepless">{t("equipment.adjustmentTypes.stepless")}</option>
              </Select>
            </Field>
            <Field label={t("equipment.fields.adjustmentUnit")}>
              <Input value={gUnit} onChange={(e) => setGUnit(e.target.value)} placeholder="clics / dial" />
            </Field>
            <Field label={t("equipment.fields.zeroPoint")}>
              <Input value={gZeroRef} onChange={(e) => setGZeroRef(e.target.value)} placeholder="Ex. Burrs touch à -2" />
            </Field>
          </div>
          <Field label={isFr ? "Prix d'achat (optionnel, €)" : "Purchase price (optional, €)"}>
            <Input type="number" step="0.01" min="0" value={gPrice} onChange={(e) => setGPrice(e.target.value)} placeholder="95.00" />
          </Field>
          <Field label={t("equipment.fields.notes")}>
            <Textarea value={gNotes} onChange={(e) => setGNotes(e.target.value)} />
          </Field>
          <label className="inline-flex items-center gap-2 text-xs cursor-pointer">
            <input type="checkbox" checked={gDefault} onChange={(e) => setGDefault(e.target.checked)} />
            {t("equipment.fields.isDefault")}
          </label>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setGrinderModal(false)}>{t("app.cancel")}</Button>
            <Button type="submit" disabled={createGrinder.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Modal>

      {/* Add Accessory Modal */}
      <Modal open={accessoryModal} onClose={() => setAccessoryModal(false)} title={t("equipment.addAccessory")}>
        <form onSubmit={handleAccessorySubmit} className="flex flex-col gap-3.5">
          <Field label={t("equipment.fields.accessoryName")}>
            <Input required value={aName} onChange={(e) => setAName(e.target.value)} placeholder="Ex. Tamper calibré 51 mm" />
          </Field>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <Field label={t("equipment.fields.accessoryCategory")}>
              <Select value={aCat} onChange={(e) => setACat(e.target.value as AccessoryCategory)}>
                {(["scale", "tamper", "wdt", "distributor", "puck_screen", "portafilter", "basket", "milk_pitcher", "water_filter", "other"] as AccessoryCategory[]).map((cat) => (
                  <option key={cat} value={cat}>
                    {t(`equipment.accessoryCategories.${cat}`)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label={t("equipment.fields.brand")}>
              <Input value={aBrand} onChange={(e) => setABrand(e.target.value)} />
            </Field>
          </div>
          <Field label={isFr ? "Prix d'achat (optionnel, €)" : "Purchase price (optional, €)"}>
            <Input type="number" step="0.01" min="0" value={aPrice} onChange={(e) => setAPrice(e.target.value)} placeholder="35.00" />
          </Field>
          <Field label={t("equipment.fields.specs")}>
            <Textarea value={aSpecs} onChange={(e) => setASpecs(e.target.value)} />
          </Field>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setAccessoryModal(false)}>{t("app.cancel")}</Button>
            <Button type="submit" disabled={createAccessory.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Modal>

      {/* Grinder Settings History Modal */}
      <Modal
        open={Boolean(historyGrinder)}
        onClose={() => setHistoryGrinder(null)}
        title={`${t("equipment.settingsHistory")} — ${historyGrinder ? `${historyGrinder.brand} ${historyGrinder.model}` : ""}`}
      >
        {grinderHistory.length === 0 ? (
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            {t("equipment.noHistory")}
          </p>
        ) : (
          <div className="flex flex-col gap-2">
            {grinderHistory.map((row) => (
              <div
                key={row.extraction_id}
                className="flex items-center justify-between gap-3 rounded-xl p-3 border text-xs"
                style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
              >
                <div>
                  <div className="font-semibold">{row.coffee_name || row.method}</div>
                  <div style={{ color: "var(--text-muted)" }}>
                    {new Date(row.extracted_at).toLocaleDateString()}
                  </div>
                </div>
                <div className="font-telemetry text-right">
                  <div className="font-semibold" style={{ color: "var(--accent-warm)" }}>
                    {row.grind_setting} {row.unit ?? ""}
                  </div>
                  <div style={{ color: "var(--text-secondary)" }}>
                    {row.dose_g ?? "—"}g → {row.yield_g ?? "—"}g · {row.duration_s ?? "—"}s
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Modal>
      <GrinderTransitionModal
        open={transitionModal}
        onClose={() => setTransitionModal(false)}
        activeGrinders={grinders.filter((g) => !g.is_archived)}
        onCompleted={invalidateAll}
      />
    </div>
  );
}
