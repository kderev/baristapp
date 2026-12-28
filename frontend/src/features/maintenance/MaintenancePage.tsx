import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertCircle, Check, Plus, Trash2, Wrench } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, EmptyState, Field, Input, Modal, Select, Textarea } from "@/components/ui/Primitives";

export function MaintenancePage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [modalOpen, setModalOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [taskType, setTaskType] = useState("shower_screen");
  const [equipKind, setEquipKind] = useState("machine");
  const [intervalDays, setIntervalDays] = useState("14");
  const [intervalShots, setIntervalShots] = useState("30");
  const [notes, setNotes] = useState("");

  const { data: schedules = [] } = useQuery({
    queryKey: ["maintenance-schedules"],
    queryFn: api.listMaintenanceSchedules,
  });
  const { data: logs = [] } = useQuery({
    queryKey: ["maintenance-logs"],
    queryFn: api.listMaintenanceLogs,
  });

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["maintenance-schedules"] });
    void queryClient.invalidateQueries({ queryKey: ["maintenance-logs"] });
  };

  const createSchedule = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createMaintenanceSchedule(payload),
    onSuccess: () => {
      invalidate();
      setModalOpen(false);
      setTitle("");
      setNotes("");
      notify(isFr ? "Rappel d'entretien créé" : "Maintenance schedule created");
    },
  });

  const logDone = useMutation({
    mutationFn: (sched: Record<string, any>) =>
      api.createMaintenanceLog({
        schedule_id: sched.id,
        task_type: sched.task_type,
        title: sched.title,
        equipment_kind: sched.equipment_kind,
        equipment_id: sched.equipment_id,
        equipment_name_snapshot: sched.equipment_name_snapshot,
      }),
    onSuccess: () => {
      invalidate();
      notify(isFr ? "Entretien enregistré" : "Maintenance logged");
    },
  });

  const deleteSchedule = useMutation({
    mutationFn: (id: string) => api.deleteMaintenanceSchedule(id),
    onSuccess: () => invalidate(),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createSchedule.mutate({
      title: title.trim(),
      task_type: taskType,
      equipment_kind: equipKind,
      interval_days: intervalDays ? parseInt(intervalDays, 10) : null,
      interval_extractions: intervalShots ? parseInt(intervalShots, 10) : null,
      notes: notes.trim() || null,
    });
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-[2rem] sm:text-4xl leading-tight font-medium">
            {isFr ? "Carnet d'entretien" : "Maintenance Log"}
          </h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Suivez vos nettoyages et détartrages selon vos échéances (jours ou nombre d'extractions). Référez-vous toujours au manuel officiel du fabricant pour les procédures spécifiques."
              : "Track cleaning and descaling by days or shot count. Always follow your manufacturer's official manual for model-specific procedures."}
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="w-4 h-4" />
          {isFr ? "Ajouter un rappel" : "Add reminder"}
        </Button>
      </header>

      {schedules.length === 0 ? (
        <EmptyState
          icon={<Wrench className="w-6 h-6" />}
          title={isFr ? "Aucun rappel configuré" : "No maintenance schedules yet"}
          description={
            isFr
              ? "Créez vos propres rappels (nettoyage porte-filtre, douchette, moulin, détartrage, filtre à eau)."
              : "Set up your own reminders (portafilter, shower screen, grinder cleaning, descaling, water filter)."
          }
          action={
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="w-4 h-4" />
              {isFr ? "Ajouter un rappel" : "Add reminder"}
            </Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {schedules.map((s: any) => (
            <Card key={s.id} className="flex flex-col gap-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-1.5 mb-1">
                    {s.is_due ? (
                      <Badge tone="danger">
                        <AlertCircle className="w-3 h-3" />
                        {isFr ? "À effectuer" : "Due"} ({s.due_reason})
                      </Badge>
                    ) : (
                      <Badge tone="olive">{isFr ? "À jour" : "Up to date"}</Badge>
                    )}
                    <Badge>{s.equipment_kind}</Badge>
                  </div>
                  <h2 className="font-editorial text-lg font-semibold">{s.title}</h2>
                </div>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => deleteSchedule.mutate(s.id)}
                  aria-label={t("app.delete")}
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </Button>
              </div>
              <div className="text-xs font-telemetry" style={{ color: "var(--text-muted)" }}>
                {s.interval_days ? `${s.interval_days}d ` : ""}
                {s.interval_extractions ? `· ${s.extractions_since_last}/${s.interval_extractions} shots` : ""}
              </div>
              <div className="flex justify-end pt-2 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                <Button size="sm" variant={s.is_due ? "warm" : "secondary"} onClick={() => logDone.mutate(s)}>
                  <Check className="w-3.5 h-3.5" />
                  {isFr ? "Marquer comme fait" : "Mark done"}
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {logs.length > 0 && (
        <section className="flex flex-col gap-2.5">
          <h2 className="font-editorial text-xl font-semibold">
            {isFr ? "Historique des opérations" : "Completed maintenance"}
          </h2>
          {logs.map((log: any) => (
            <Card key={log.id} className="p-3.5 flex items-center justify-between gap-3 text-sm">
              <div>
                <div className="font-medium">{log.title}</div>
                <div className="text-xs" style={{ color: "var(--text-muted)" }}>
                  {new Date(log.performed_at).toLocaleDateString()}
                  {log.notes ? ` · ${log.notes}` : ""}
                </div>
              </div>
              {log.next_due_date && (
                <Badge tone="neutral" className="font-telemetry">
                  → {log.next_due_date}
                </Badge>
              )}
            </Card>
          ))}
        </section>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={isFr ? "Nouveau rappel d'entretien" : "New maintenance schedule"}>
        <form onSubmit={handleSubmit} className="flex flex-col gap-3.5">
          <Field label={isFr ? "Opération" : "Task title"}>
            <Input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Ex. Nettoyage douchette & porte-filtre" />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Type">
              <Select value={taskType} onChange={(e) => setTaskType(e.target.value)}>
                <option value="portafilter_clean">Porte-filtre / Paniers</option>
                <option value="shower_screen">Douchette</option>
                <option value="grinder_clean">Moulin</option>
                <option value="descaling">Détartrage</option>
                <option value="water_filter">Filtre à eau</option>
                <option value="burr_check">Meules</option>
                <option value="custom">Autre</option>
              </Select>
            </Field>
            <Field label={isFr ? "Équipement" : "Equipment"}>
              <Select value={equipKind} onChange={(e) => setEquipKind(e.target.value)}>
                <option value="machine">Machine</option>
                <option value="grinder">Moulin</option>
                <option value="accessory">Accessoire</option>
                <option value="general">Général</option>
              </Select>
            </Field>
            <Field label={isFr ? "Tous les N jours" : "Every N days"}>
              <Input type="number" min={1} value={intervalDays} onChange={(e) => setIntervalDays(e.target.value)} />
            </Field>
            <Field label={isFr ? "Ou tous les N shots" : "Or every N shots"}>
              <Input type="number" min={1} value={intervalShots} onChange={(e) => setIntervalShots(e.target.value)} />
            </Field>
          </div>
          <Field label="Notes">
            <Textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
          </Field>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setModalOpen(false)}>{t("app.cancel")}</Button>
            <Button type="submit" disabled={createSchedule.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
