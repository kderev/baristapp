import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookMarked, Download, Play, Plus, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
import { Badge, Button, Card, ConfirmModal, type Confirmation, Field, Input, Modal, Select, Textarea } from "@/components/ui/Primitives";
import type { Recipe, TimerConvention } from "@/lib/types";
import { ExtractionTimer } from "@/components/timer/ExtractionTimer";

export function RecipesPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [confirmation, setConfirmation] = useState<Confirmation | null>(null);
  const categories = [
    ["espresso", "Espresso"], ["ristretto", "Ristretto"], ["lungo", "Lungo"],
    ["americano", "Americano"], ["flat_white", "Flat White"], ["cappuccino", "Cappuccino"],
    ["latte", "Latte"], ["iced_latte", isFr ? "Latte glacé" : "Iced latte"],
    ["espresso_tonic", "Espresso Tonic"], ["v60", "V60"], ["aeropress", "AeroPress"],
    ["cold_brew", "Cold Brew"], ["moka", isFr ? "Cafetière italienne" : "Moka pot"],
    ["chemex", "Chemex"], ["french_press", isFr ? "Cafetière à piston" : "French press"],
    ["filter_other", isFr ? "Autre filtre" : "Other filter"],
  ];
  const [category, setCategory] = useState("");
  const [guidedRecipe, setGuidedRecipe] = useState<Recipe | null>(null);
  const [guidedStepIdx, setGuidedStepIdx] = useState(0);
  const [guidedTimerConvention, setGuidedTimerConvention] = useState<TimerConvention>("pump_start");
  const [createOpen, setCreateOpen] = useState(false);

  const [title, setTitle] = useState("");
  const [cat, setCat] = useState("espresso");
  const [difficulty, setDifficulty] = useState("beginner");
  const [desc, setDesc] = useState("");
  const [ingredientsText, setIngredientsText] = useState(isFr ? "Café: 18 g\nEau: 36 g" : "Coffee: 18 g\nWater: 36 g");
  const [stepsText, setStepsText] = useState(isFr ? "Moudre et préparer la galette\nExtraire jusqu'au poids cible" : "Grind and prepare the puck\nBrew to the target weight");
  const [tips, setTips] = useState("");

  const { data: recipes = [] } = useQuery({
    queryKey: ["recipes", category],
    queryFn: () => api.listRecipes(category || undefined),
  });

  const createMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api.createRecipe(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["recipes"] });
      setCreateOpen(false);
      setTitle("");
      setDesc("");
      notify(isFr ? "Recette enregistrée" : "Recipe saved");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteRecipe(id),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ["recipes"] }),
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const handleExportJson = (recipe: Recipe) => {
    const blob = new Blob([JSON.stringify(recipe, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${String(recipe.title).toLowerCase().replace(/[^a-z0-9]+/g, "-")}.json`;
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    const ingredients = ingredientsText
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line) => {
        const [name, ...rest] = line.split(":");
        return { name: name.trim(), amount: rest.join(":").trim() || "—" };
      });
    const steps = stepsText
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line, i) => ({
        title: `${isFr ? "Étape" : "Step"} ${i + 1}`,
        instruction: line,
        duration_s: null,
      }));
    createMutation.mutate({
      title: title.trim(),
      category: cat,
      difficulty,
      description: desc.trim() || null,
      ingredients,
      steps,
      tips: tips.trim() || null,
    });
  };

  return (
    <div className="flex flex-col gap-5">
      <ConfirmModal request={confirmation} onClose={() => setConfirmation(null)} />
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="font-editorial text-3xl font-semibold">
            {isFr ? "Carnet de recettes" : "Recipe Book"}
          </h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Des points de départ adaptables selon votre café, votre matériel et vos goûts."
              : "Adaptable starting points tailored to your beans, gear, and palate."}
          </p>
        </div>
        <Button onClick={() => setCreateOpen(true)}>
          <Plus className="w-4 h-4" />
          {isFr ? "Créer une recette" : "Create recipe"}
        </Button>
      </header>

      <div className="flex flex-wrap gap-2">
        {[["", t("app.all")], ...categories].map(([val, label]) => (
          <button
            key={val || "all"}
            type="button"
            onClick={() => setCategory(val)}
            className="px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
            style={{
              backgroundColor: category === val ? "var(--accent-primary)" : "var(--bg-surface)",
              color: category === val ? "var(--accent-primary-fg)" : "var(--text-secondary)",
              borderColor: category === val ? "var(--accent-primary)" : "var(--border-subtle)",
            }}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {recipes.map((r) => (
          <Card key={r.id} className="flex flex-col gap-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex flex-wrap items-center gap-1.5 mb-1">
                  <Badge tone={r.is_builtin ? "neutral" : "olive"}>
                    {r.is_builtin ? (isFr ? "Base BaristApp" : "Starter") : (isFr ? "Personnelle" : "Personal")}
                  </Badge>
                  <Badge>{r.difficulty}</Badge>
                </div>
                <h2 className="font-editorial text-xl font-semibold">{r.title}</h2>
              </div>
              <BookMarked className="w-4 h-4 shrink-0" style={{ color: "var(--accent-warm)" }} />
            </div>

            {r.description && (
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {r.description}
              </p>
            )}

            {Array.isArray(r.ingredients) && r.ingredients.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {r.ingredients.map((ing: any, idx: number) => (
                  <span
                    key={idx}
                    className="text-[11px] px-2.5 py-1 rounded-lg font-telemetry"
                    style={{ backgroundColor: "var(--bg-subtle)", color: "var(--text-primary)" }}
                  >
                    {ing.name}: {ing.amount}
                  </span>
                ))}
              </div>
            )}

            {r.tips && (
              <p className="text-xs italic" style={{ color: "var(--text-muted)" }}>
                {r.tips}
              </p>
            )}

            <div className="flex flex-wrap items-center gap-2 pt-2 mt-auto border-t" style={{ borderColor: "var(--border-subtle)" }}>
              <Button
                size="sm"
                onClick={() => {
                  setGuidedRecipe(r);
                  setGuidedStepIdx(0);
                }}
              >
                <Play className="w-3.5 h-3.5" />
                {isFr ? "Préparation guidée" : "Guided brew"}
              </Button>
              <Button size="sm" variant="secondary" onClick={() => handleExportJson(r)}>
                <Download className="w-3.5 h-3.5" />
                JSON
              </Button>
              {!r.is_builtin && (
                <Button
                  size="sm"
                  variant="ghost"
                  className="ml-auto"
                  onClick={() => setConfirmation({ message: r.title, confirm: () => deleteMutation.mutate(r.id) })}
                  aria-label={t("app.delete")}
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </Button>
              )}
            </div>
          </Card>
        ))}
      </div>

      {/* Guided Brew Mode Modal */}
      <Modal
        open={Boolean(guidedRecipe)}
        onClose={() => setGuidedRecipe(null)}
        title={guidedRecipe?.title ?? ""}
      >
        {guidedRecipe && (
          <div className="flex flex-col gap-4">
            {Array.isArray(guidedRecipe.steps) && guidedRecipe.steps.length > 0 && (
              <>
                <div className="text-xs font-telemetry" style={{ color: "var(--text-muted)" }}>
                  {isFr ? "Étape" : "Step"} {guidedStepIdx + 1} / {guidedRecipe.steps.length}
                </div>
                <div
                  className="rounded-xl p-4 border"
                  style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-strong)" }}
                >
                  <h3 className="font-editorial text-lg font-semibold">
                    {guidedRecipe.steps[guidedStepIdx]?.title}
                  </h3>
                  <p className="text-sm mt-1.5 leading-relaxed">
                    {guidedRecipe.steps[guidedStepIdx]?.instruction}
                  </p>
                  {guidedRecipe.steps[guidedStepIdx]?.duration_s && (
                    <Badge tone="warm" className="mt-3 font-telemetry">
                      ~{guidedRecipe.steps[guidedStepIdx].duration_s} s
                    </Badge>
                  )}
                </div>

                <ExtractionTimer
                  convention={guidedTimerConvention}
                  onConventionChange={setGuidedTimerConvention}
                />

                <div className="flex items-center justify-between gap-2">
                  <Button
                    variant="secondary"
                    disabled={guidedStepIdx === 0}
                    onClick={() => setGuidedStepIdx((i) => Math.max(0, i - 1))}
                  >
                    {t("app.back")}
                  </Button>
                  {guidedStepIdx < guidedRecipe.steps.length - 1 ? (
                    <Button onClick={() => setGuidedStepIdx((i) => i + 1)}>
                      {t("app.next")}
                    </Button>
                  ) : (
                    <Button onClick={() => setGuidedRecipe(null)}>{t("app.finish")}</Button>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </Modal>

      {/* Create Personal Recipe Modal */}
      <Modal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        title={isFr ? "Nouvelle recette personnelle" : "New personal recipe"}
      >
        <form onSubmit={handleCreate} className="flex flex-col gap-3.5">
          <Field label={isFr ? "Titre" : "Title"}>
            <Input required value={title} onChange={(e) => setTitle(e.target.value)} />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label={isFr ? "Catégorie" : "Category"}>
              <Select value={cat} onChange={(e) => setCat(e.target.value)}>
                {categories.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
              </Select>
            </Field>
            <Field label={isFr ? "Difficulté" : "Difficulty"}>
              <Select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                <option value="beginner">{t("onboarding.levels.beginner")}</option>
                <option value="intermediate">{isFr ? "Intermédiaire" : "Intermediate"}</option>
                <option value="advanced">{isFr ? "Avancé" : "Advanced"}</option>
              </Select>
            </Field>
          </div>
          <Field label={isFr ? "Description" : "Description"}>
            <Input value={desc} onChange={(e) => setDesc(e.target.value)} />
          </Field>
          <Field label={isFr ? "Ingrédients (Nom: Quantité par ligne)" : "Ingredients (Name: Amount per line)"}>
            <Textarea value={ingredientsText} onChange={(e) => setIngredientsText(e.target.value)} />
          </Field>
          <Field label={isFr ? "Étapes (1 par ligne)" : "Steps (1 per line)"}>
            <Textarea value={stepsText} onChange={(e) => setStepsText(e.target.value)} />
          </Field>
          <Field label={isFr ? "Conseils" : "Tips"}>
            <Input value={tips} onChange={(e) => setTips(e.target.value)} />
          </Field>
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setCreateOpen(false)}>{t("app.cancel")}</Button>
            <Button type="submit" disabled={createMutation.isPending}>{t("app.save")}</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
