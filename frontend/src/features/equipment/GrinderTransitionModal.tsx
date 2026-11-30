import React, { useEffect, useState } from "react";
import { ArrowRight, CheckCircle2, Info } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import type { AdjustmentType, BurrType, Grinder, GrinderType } from "@/lib/types";
import { Button, Field, Input, Modal, Select } from "@/components/ui/Primitives";

export function GrinderTransitionModal({
  open,
  onClose,
  activeGrinders,
  onCompleted,
}: {
  open: boolean;
  onClose: () => void;
  activeGrinders: Grinder[];
  onCompleted: () => void;
}) {
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();

  const [outgoingId, setOutgoingId] = useState<string>(activeGrinders[0]?.id ?? "");
  const [archiveOutgoing, setArchiveOutgoing] = useState(true);
  const [brand, setBrand] = useState("");
  const [model, setModel] = useState("");
  const [grinderType, setGrinderType] = useState<GrinderType>("electric_single_dose");
  const [burrType, setBurrType] = useState<BurrType>("flat");
  const [burrSize, setBurrSize] = useState("54");
  const [adjustmentType, setAdjustmentType] = useState<AdjustmentType>("stepless");
  const [unit, setUnit] = useState("dial");
  const [saving, setSaving] = useState(false);
  const [doneName, setDoneName] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    if (!outgoingId || !activeGrinders.some((g) => g.id === outgoingId)) {
      setOutgoingId(activeGrinders[0]?.id ?? "");
    }
  }, [open, activeGrinders, outgoingId]);

  const handleTransition = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!brand.trim() || !model.trim()) return;
    setSaving(true);
    try {
      const parsedBurr = burrSize.trim() ? parseFloat(burrSize) : null;
      await api.createGrinder({
        brand: brand.trim(),
        model: model.trim(),
        grinder_type: grinderType,
        burr_type: burrType,
        burr_diameter_mm: parsedBurr != null && Number.isFinite(parsedBurr) && parsedBurr > 0 ? parsedBurr : null,
        adjustment_type: adjustmentType,
        adjustment_unit: unit.trim() || null,
        is_default: true,
      });
      const targetOutgoingId = outgoingId || activeGrinders[0]?.id || "";
      if (archiveOutgoing && targetOutgoingId) {
        await api.updateGrinder(targetOutgoingId, { is_archived: true, is_default: false });
      }
      setDoneName(`${brand.trim()} ${model.trim()}`);
      onCompleted();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Error", "error");
    } finally {
      setSaving(false);
    }
  };

  const handleClose = () => {
    setDoneName(null);
    setBrand("");
    setModel("");
    onClose();
  };

  return (
    <Modal
      open={open}
      onClose={handleClose}
      title={isFr ? "Transition vers un nouveau moulin" : "Switch to a new grinder"}
    >
      {doneName ? (
        <div className="flex flex-col gap-4">
          <div className="flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5" style={{ color: "var(--accent-sage)" }} />
            <div>
              <h3 className="font-editorial text-xl font-medium">
                {isFr ? `${doneName} est prêt !` : `${doneName} is ready!`}
              </h3>
              <p className="text-xs mt-1 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {isFr
                  ? "Votre ancien historique reste intact et associé à votre ancien moulin. BaristApp ne copiera jamais les anciens chiffres de mouture vers votre nouveau moulin."
                  : "Your previous history stays intact on your old grinder. BaristApp will never carry over old grind numbers to your new grinder."}
              </p>
            </div>
          </div>

          <div
            className="rounded-2xl p-4 border text-xs leading-relaxed flex flex-col gap-2"
            style={{ backgroundColor: "var(--bg-canvas)", borderColor: "var(--border-subtle)" }}
          >
            <div className="eyebrow text-[10px]" style={{ color: "var(--accent-warm)" }}>
              {isFr ? "Méthode pour votre 1re extraction" : "How to dial in your first shot"}
            </div>
            <ol className="list-decimal pl-4 flex flex-col gap-1.5" style={{ color: "var(--text-secondary)" }}>
              <li>
                {isFr
                  ? "Repérez d'abord le point zéro réel (ou suivez le manuel constructeur) et conservez votre dose habituelle constante."
                  : "Find your grinder's true zero point (per manufacturer guidance) and keep your usual dose fixed."}
              </li>
              <li>
                {isFr
                  ? "Démarrez sur une mouture de base prudente, notez le réglage exact et mesurez le débit + la durée."
                  : "Start from a conservative baseline setting, log the exact dial number, and record flow + time."}
              </li>
              <li>
                {isFr
                  ? "Ajustez une seule variable (finesse) jusqu'à équilibrer acidité et amertume en tasse."
                  : "Adjust one variable at a time (grind fineness) until acidity and bitterness taste balanced."}
              </li>
            </ol>
          </div>

          <Button onClick={handleClose} className="w-full">
            {isFr ? "C'est noté" : "Got it"}
          </Button>
        </div>
      ) : (
        <form onSubmit={handleTransition} className="flex flex-col gap-4">
          <div
            className="rounded-xl p-3.5 text-xs flex items-start gap-2.5 leading-relaxed"
            style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-secondary)" }}
          >
            <Info className="w-4 h-4 shrink-0 mt-0.5" style={{ color: "var(--accent-warm)" }} />
            <span>
              {isFr
                ? "Les réglages numériques de deux moulins différents (ex. Kingrinder K2 → DF54) ne sont jamais comparables. Cet assistant archive proprement l'ancien moulin tout en préservant 100 % de vos extractions passées."
                : "Numeric grind settings across different grinders (e.g. Kingrinder K2 → DF54) are never comparable. This guide cleanly archives your previous grinder while preserving 100% of past shots."}
            </span>
          </div>

          {activeGrinders.length > 0 && (
            <div className="flex flex-col gap-2">
              <Field label={isFr ? "Moulin à archiver" : "Outgoing grinder"}>
                <Select value={outgoingId} onChange={(e) => setOutgoingId(e.target.value)}>
                  {activeGrinders.map((g) => (
                    <option key={g.id} value={g.id}>
                      {g.brand} {g.model}
                    </option>
                  ))}
                </Select>
              </Field>
              <label className="inline-flex items-center gap-2 text-xs cursor-pointer" style={{ color: "var(--text-secondary)" }}>
                <input
                  type="checkbox"
                  checked={archiveOutgoing}
                  onChange={(e) => setArchiveOutgoing(e.target.checked)}
                  className="accent-[var(--accent-warm)]"
                />
                {isFr
                  ? "Archiver l'ancien moulin (historique conservé, masqué des nouveaux tirages)"
                  : "Archive outgoing grinder (keeps history, hides from new shots)"}
              </label>
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <Field label={isFr ? "Nouvelle marque" : "New brand"}>
              <Input required value={brand} onChange={(e) => setBrand(e.target.value)} placeholder="Ex. DF, Niche, Timemore..." />
            </Field>
            <Field label={isFr ? "Nouveau modèle" : "New model"}>
              <Input required value={model} onChange={(e) => setModel(e.target.value)} placeholder="Ex. DF54, Niche Zero..." />
            </Field>
            <Field label={isFr ? "Type" : "Type"}>
              <Select value={grinderType} onChange={(e) => setGrinderType(e.target.value as GrinderType)}>
                <option value="electric_single_dose">{isFr ? "Électrique mono-dose" : "Electric single-dose"}</option>
                <option value="electric_hopper">{isFr ? "Électrique à trémie" : "Electric hopper"}</option>
                <option value="manual">{isFr ? "Manuel" : "Manual"}</option>
              </Select>
            </Field>
            <Field label={isFr ? "Meules" : "Burrs"}>
              <Select value={burrType} onChange={(e) => setBurrType(e.target.value as BurrType)}>
                <option value="flat">{isFr ? "Plates" : "Flat"}</option>
                <option value="conical">{isFr ? "Coniques" : "Conical"}</option>
                <option value="other">{isFr ? "Autre" : "Other"}</option>
              </Select>
            </Field>
            <Field label={isFr ? "Diamètre meules (mm)" : "Burr size (mm)"}>
              <Input type="number" value={burrSize} onChange={(e) => setBurrSize(e.target.value)} placeholder="54" />
            </Field>
            <Field label={isFr ? "Unité de réglage" : "Adjustment unit"}>
              <Input value={unit} onChange={(e) => setUnit(e.target.value)} placeholder="dial / clics / microns" />
            </Field>
          </div>

          <Field label={isFr ? "Type de réglage" : "Adjustment"}>
            <Select value={adjustmentType} onChange={(e) => setAdjustmentType(e.target.value as AdjustmentType)}>
              <option value="stepless">{isFr ? "Continu (stepless)" : "Stepless"}</option>
              <option value="stepped">{isFr ? "Cranté (stepped)" : "Stepped"}</option>
            </Select>
          </Field>

          <Button type="submit" variant="warm" disabled={saving} className="w-full mt-1">
            <ArrowRight className="w-4 h-4" />
            {saving
              ? isFr
                ? "Transition en cours..."
                : "Switching..."
              : isFr
                ? "Effectuer la transition"
                : "Complete grinder switch"}
          </Button>
        </form>
      )}
    </Modal>
  );
}
