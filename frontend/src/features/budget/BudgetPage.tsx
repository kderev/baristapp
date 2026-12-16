import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  Coffee,
  Download,
  PiggyBank,
  Plus,
  RefreshCw,
  Scale,
  Sparkles,
  Target,
  Trash2,
  TrendingUp,
  Wallet,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, getUploadUrl } from "@/lib/api";
import { formatCurrency } from "@/lib/calculations";
import { useI18n } from "@/i18n";
import { useToast } from "@/components/ui/ToastProvider";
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
import { ImageUpload } from "@/components/ui/ImageUpload";

type BudgetTab = "overview" | "expenses" | "cafe_roi" | "goals";
type PeriodKey = "week" | "month" | "quarter" | "year" | "all" | "custom";

const CATEGORY_COLORS: Record<string, string> = {
  coffee_beans: "#B5612C",
  machine: "#1C1511",
  grinder: "#5C6B4D",
  accessory: "#DF9E64",
  maintenance: "#7EA988",
  consumables: "#9E7B56",
  milk_ingredients: "#C98F5D",
  other: "#8A7B6E",
};

const CATEGORIES: Array<{ value: string; fr: string; en: string }> = [
  { value: "coffee_beans", fr: "Grains de café", en: "Coffee beans" },
  { value: "machine", fr: "Machine à espresso", en: "Espresso machine" },
  { value: "grinder", fr: "Moulin", en: "Grinder" },
  { value: "accessory", fr: "Accessoires", en: "Accessories" },
  { value: "maintenance", fr: "Produits d'entretien", en: "Maintenance products" },
  { value: "consumables", fr: "Filtres & consommables", en: "Filters & consumables" },
  { value: "milk_ingredients", fr: "Lait & ingrédients", en: "Milk & ingredients" },
  { value: "other", fr: "Autres dépenses", en: "Other expenses" },
];

const DEFAULT_DRINK_LABELS: Record<string, { fr: string; en: string }> = {
  espresso: { fr: "Espresso", en: "Espresso" },
  double_espresso: { fr: "Double espresso", en: "Double espresso" },
  cappuccino: { fr: "Cappuccino", en: "Cappuccino" },
  latte: { fr: "Latte", en: "Latte" },
  flat_white: { fr: "Flat white", en: "Flat white" },
  americano: { fr: "Americano", en: "Americano" },
  filter: { fr: "Café filtre", en: "Filter coffee" },
  cold_brew: { fr: "Cold Brew", en: "Cold Brew" },
};

export function BudgetPage() {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [tab, setTab] = useState<BudgetTab>("overview");
  const [period, setPeriod] = useState<PeriodKey>("month");
  const [customStart, setCustomStart] = useState("");
  const [customEnd, setCustomEnd] = useState("");
  const [includeAmort, setIncludeAmort] = useState(false);

  // Expenses filter & modal state
  const [catFilter, setCatFilter] = useState("");
  const [searchExp, setSearchExp] = useState("");
  const [expenseModal, setExpenseModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [expName, setExpName] = useState("");
  const [expCat, setExpCat] = useState("coffee_beans");
  const [expPrice, setExpPrice] = useState("");
  const [expQty, setExpQty] = useState("1");
  const [expUnit, setExpUnit] = useState("");
  const [expDate, setExpDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [expVendor, setExpVendor] = useState("");
  const [expNotes, setExpNotes] = useState("");
  const [expPhotoId, setExpPhotoId] = useState<string | null>(null);

  // Settings / goals form state
  const [currency, setCurrency] = useState("EUR");
  const [monthlyBudget, setMonthlyBudget] = useState("");
  const [annualBudget, setAnnualBudget] = useState("");
  const [savingsGoal, setSavingsGoal] = useState("");
  const [savingsGoalLabel, setSavingsGoalLabel] = useState("");
  const [defaultMilkCost, setDefaultMilkCost] = useState("0.25");
  const [defaultConsCost, setDefaultConsCost] = useState("0.05");
  const [machineAmortShots, setMachineAmortShots] = useState("1500");
  const [grinderAmortShots, setGrinderAmortShots] = useState("2500");
  const [cafePrices, setCafePrices] = useState<Record<string, string>>({});
  const [newDrinkName, setNewDrinkName] = useState("");
  const [newDrinkPrice, setNewDrinkPrice] = useState("");

  const { data: dashboard, isLoading } = useQuery({
    queryKey: ["budget-dashboard", period, customStart, customEnd, includeAmort],
    queryFn: () =>
      api.getBudgetDashboard({
        period,
        start_date: period === "custom" ? customStart || undefined : undefined,
        end_date: period === "custom" ? customEnd || undefined : undefined,
        include_amortization: includeAmort,
      }),
  });

  const { data: expenses = [] } = useQuery({
    queryKey: ["budget-expenses", catFilter, searchExp],
    queryFn: () =>
      api.listBudgetExpenses({
        category: catFilter || undefined,
        search: searchExp || undefined,
      }),
  });

  const { data: settingsData } = useQuery({
    queryKey: ["budget-settings"],
    queryFn: api.getBudgetSettings,
  });

  useEffect(() => {
    if (!settingsData) return;
    const s = settingsData;
    setCurrency(s.currency || "EUR");
    setMonthlyBudget(s.monthly_budget != null ? String(s.monthly_budget) : "");
    setAnnualBudget(s.annual_budget != null ? String(s.annual_budget) : "");
    setSavingsGoal(s.savings_goal != null ? String(s.savings_goal) : "");
    setSavingsGoalLabel(s.savings_goal_label || "");
    setDefaultMilkCost(String(s.default_milk_cost ?? 0.25));
    setDefaultConsCost(String(s.default_consumable_cost ?? 0.05));
    setMachineAmortShots(String(s.default_machine_amortization_shots ?? 1500));
    setGrinderAmortShots(String(s.default_grinder_amortization_shots ?? 2500));
    if (s.cafe_prices && typeof s.cafe_prices === "object") {
      const mapped: Record<string, string> = {};
      Object.entries(s.cafe_prices as Record<string, number>).forEach(([k, v]) => {
        mapped[k] = String(v);
      });
      setCafePrices(mapped);
    }
  }, [settingsData]);

  const invalidateBudget = () => {
    void queryClient.invalidateQueries({ queryKey: ["budget-dashboard"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-expenses"] });
    void queryClient.invalidateQueries({ queryKey: ["budget-settings"] });
    void queryClient.invalidateQueries({ queryKey: ["dashboard-today"] });
  };

  const syncMutation = useMutation({
    mutationFn: api.syncBudgetCatalog,
    onSuccess: (res) => {
      invalidateBudget();
      notify(
        isFr
          ? `Synchronisation terminée : ${res.synced_bags} paquet(s) et ${res.synced_equipment} équipement(s) importés.`
          : `Synced ${res.synced_bags} coffee bag(s) and ${res.synced_equipment} equipment item(s).`
      );
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const saveExpenseMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) =>
      editingId ? api.updateBudgetExpense(editingId, payload) : api.createBudgetExpense(payload),
    onSuccess: () => {
      invalidateBudget();
      setExpenseModal(false);
      resetExpenseForm();
      notify(isFr ? "Dépense enregistrée." : "Expense saved.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const deleteExpenseMutation = useMutation({
    mutationFn: api.deleteBudgetExpense,
    onSuccess: () => {
      invalidateBudget();
      notify(isFr ? "Dépense supprimée." : "Expense deleted.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const saveSettingsMutation = useMutation({
    mutationFn: api.updateBudgetSettings,
    onSuccess: () => {
      invalidateBudget();
      notify(isFr ? "Paramètres budgétaires enregistrés." : "Budget settings saved.");
    },
    onError: (err) => notify(err instanceof Error ? err.message : t("app.errorGeneric"), "error"),
  });

  const resetExpenseForm = () => {
    setEditingId(null);
    setExpName("");
    setExpCat("coffee_beans");
    setExpPrice("");
    setExpQty("1");
    setExpUnit("");
    setExpDate(new Date().toISOString().slice(0, 10));
    setExpVendor("");
    setExpNotes("");
    setExpPhotoId(null);
  };

  const openEditExpense = (exp: Record<string, any>) => {
    setEditingId(exp.id);
    setExpName(exp.name || "");
    setExpCat(exp.category || "other");
    setExpPrice(String(exp.price ?? ""));
    setExpQty(String(exp.quantity ?? 1));
    setExpUnit(exp.unit || "");
    setExpDate(exp.purchase_date || new Date().toISOString().slice(0, 10));
    setExpVendor(exp.vendor || "");
    setExpNotes(exp.notes || "");
    setExpPhotoId(exp.receipt_photo_id || null);
    setExpenseModal(true);
  };

  const handleSubmitExpense = (e: React.FormEvent) => {
    e.preventDefault();
    const parsedPrice = parseFloat(expPrice);
    if (Number.isNaN(parsedPrice) || parsedPrice < 0) return;
    saveExpenseMutation.mutate({
      name: expName.trim(),
      category: expCat,
      price: parsedPrice,
      currency,
      quantity: Math.max(0.01, parseFloat(expQty) || 1),
      unit: expUnit.trim() || null,
      purchase_date: expDate,
      vendor: expVendor.trim() || null,
      notes: expNotes.trim() || null,
      receipt_photo_id: expPhotoId,
    });
  };

  const handleSaveSettings = (e: React.FormEvent) => {
    e.preventDefault();
    saveSettingsMutation.mutate({
      currency,
      monthly_budget: monthlyBudget !== "" ? parseFloat(monthlyBudget) : null,
      annual_budget: annualBudget !== "" ? parseFloat(annualBudget) : null,
      savings_goal: savingsGoal !== "" ? parseFloat(savingsGoal) : null,
      savings_goal_label: savingsGoalLabel.trim() || null,
      default_milk_cost: parseFloat(defaultMilkCost) || 0.25,
      default_consumable_cost: parseFloat(defaultConsCost) || 0.05,
      default_machine_amortization_shots: parseInt(machineAmortShots, 10) || 1500,
      default_grinder_amortization_shots: parseInt(grinderAmortShots, 10) || 2500,
    });
  };

  const handleSaveCafePrices = (e: React.FormEvent) => {
    e.preventDefault();
    const payload: Record<string, number> = {};
    Object.entries(cafePrices).forEach(([k, v]) => {
      const num = parseFloat(v);
      if (!Number.isNaN(num) && num >= 0) payload[k] = num;
    });
    if (newDrinkName.trim() && newDrinkPrice !== "") {
      const slug = newDrinkName
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "_");
      const val = parseFloat(newDrinkPrice);
      if (slug && !Number.isNaN(val) && val >= 0) {
        payload[slug] = val;
      }
      setNewDrinkName("");
      setNewDrinkPrice("");
    }
    saveSettingsMutation.mutate({ cafe_prices: payload });
  };

  const catLabel = (cat: string) => {
    const found = CATEGORIES.find((c) => c.value === cat);
    return found ? (isFr ? found.fr : found.en) : cat;
  };

  const d = (dashboard ?? {}) as Record<string, any>;
  const kpis = (d.kpis ?? {}) as Record<string, any>;
  const cafe = (d.cafe_comparison ?? {}) as Record<string, any>;
  const cur = (d.currency as string) || currency || "EUR";
  const categoryBreakdown: Array<Record<string, any>> = Array.isArray(d.category_breakdown)
    ? d.category_breakdown
    : [];
  const spendSeries: Array<Record<string, any>> = Array.isArray(d.spend_series) ? d.spend_series : [];
  const equipmentRoi: Array<Record<string, any>> = Array.isArray(d.equipment_roi) ? d.equipment_roi : [];
  const coffeePrices: Array<Record<string, any>> = Array.isArray(d.coffee_prices) ? d.coffee_prices : [];
  const bestCoffees: Array<Record<string, any>> = Array.isArray(d.best_value_coffees)
    ? d.best_value_coffees
    : [];
  const bestOrigins: Array<Record<string, any>> = Array.isArray(d.best_value_origins)
    ? d.best_value_origins
    : [];
  const budgetHistory: Array<Record<string, any>> = Array.isArray(d.budget_history)
    ? d.budget_history
    : [];

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="eyebrow" style={{ color: "var(--accent-sage)" }}>
            {isFr ? "Gestion financière" : "Financial clarity"}
          </p>
          <h1 className="font-editorial text-3xl sm:text-4xl font-medium mt-1">Coffee Budget</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
            {isFr
              ? "Suivez le coût réel de chaque tasse, vos achats et vos économies face aux coffee shops."
              : "Track real cost per cup, purchases, equipment amortization, and coffee-shop savings."}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => syncMutation.mutate()}
            disabled={syncMutation.isPending}
          >
            <RefreshCw className={`w-3.5 h-3.5 ${syncMutation.isPending ? "animate-spin" : ""}`} />
            {isFr ? "Synchroniser" : "Sync catalog"}
          </Button>
          <Button
            size="sm"
            onClick={() => {
              resetExpenseForm();
              setExpenseModal(true);
            }}
          >
            <Plus className="w-4 h-4" />
            {isFr ? "Nouvelle dépense" : "Add expense"}
          </Button>
        </div>
      </header>
      {!!dashboard?.excluded_currencies?.length && (
        <p role="status" className="rounded-xl p-3 text-sm" style={{ backgroundColor: "var(--accent-warm-soft)" }}>
          {isFr
            ? "Les totaux en " + dashboard.currency + " excluent les montants en "
            : "Totals in " + dashboard.currency + " exclude amounts in "}
          {dashboard.excluded_currencies.join(", ")}.
        </p>
      )}

      {/* Navigation Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b pb-3" style={{ borderColor: "var(--border-subtle)" }}>
        {(
          [
            ["overview", isFr ? "Tableau de bord" : "Dashboard", TrendingUp],
            ["expenses", isFr ? `Dépenses (${expenses.length})` : `Expenses (${expenses.length})`, Wallet],
            ["cafe_roi", isFr ? "Coffee Shop & ROI" : "Coffee Shop & ROI", PiggyBank],
            ["goals", isFr ? "Budget & Export" : "Budget & Export", Target],
          ] as const
        ).map(([key, label, Icon]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold cursor-pointer border"
            style={{
              backgroundColor: tab === key ? "var(--accent-primary)" : "var(--bg-surface)",
              color: tab === key ? "var(--accent-primary-fg)" : "var(--text-secondary)",
              borderColor: tab === key ? "var(--accent-primary)" : "var(--border-subtle)",
            }}
          >
            <Icon className="w-3.5 h-3.5" />
            {label}
          </button>
        ))}
      </div>

      {/* Period & Amortization Controls on Dashboard */}
      {tab === "overview" && (
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-1.5">
            {(
              [
                ["week", isFr ? "Semaine" : "Week"],
                ["month", isFr ? "Mois" : "Month"],
                ["quarter", isFr ? "Trimestre" : "Quarter"],
                ["year", isFr ? "Année" : "Year"],
                ["all", isFr ? "Tout" : "All"],
                ["custom", isFr ? "Personnalisée" : "Custom"],
              ] as const
            ).map(([k, lbl]) => (
              <button
                key={k}
                type="button"
                onClick={() => setPeriod(k)}
                className="px-3 py-1.5 rounded-full text-xs font-medium border cursor-pointer"
                style={{
                  backgroundColor: period === k ? "var(--accent-warm-soft)" : "var(--bg-surface)",
                  color: period === k ? "var(--accent-warm)" : "var(--text-secondary)",
                  borderColor: period === k ? "var(--accent-warm)" : "var(--border-subtle)",
                }}
              >
                {lbl}
              </button>
            ))}
          </div>
          <label className="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none" style={{ color: "var(--text-secondary)" }}>
            <input
              type="checkbox"
              checked={includeAmort}
              onChange={(e) => setIncludeAmort(e.target.checked)}
              className="rounded"
            />
            {isFr ? "Inclure l'amortissement matériel" : "Include equipment amortization"}
          </label>
        </div>
      )}

      {tab === "overview" && period === "custom" && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-md">
          <Field label={isFr ? "Du" : "From"}>
            <Input type="date" value={customStart} onChange={(e) => setCustomStart(e.target.value)} />
          </Field>
          <Field label={isFr ? "Au" : "To"}>
            <Input type="date" value={customEnd} onChange={(e) => setCustomEnd(e.target.value)} />
          </Field>
        </div>
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-64 md:col-span-2" />
        </div>
      ) : (
        <>
          {/* ==================== TAB 1: OVERVIEW ==================== */}
          {tab === "overview" && (
            <div className="flex flex-col gap-6">
              {/* Primary KPI Strip */}
              <div className="surface-card rounded-2xl grid grid-cols-2 lg:grid-cols-4 overflow-hidden">
                {[
                  {
                    label: isFr ? "Dépenses du mois" : "This month",
                    value: formatCurrency(kpis.month_spend ?? 0, cur, locale),
                    sub:
                      kpis.projected_month_end_spend != null
                        ? `${isFr ? "Prév. fin mois" : "EOM est."}: ${formatCurrency(kpis.projected_month_end_spend, cur, locale)}`
                        : null,
                  },
                  {
                    label: isFr ? "Dépenses de l'année" : "This year",
                    value: formatCurrency(kpis.year_spend ?? 0, cur, locale),
                    sub: `${isFr ? "Total cumulé" : "All-time"}: ${formatCurrency(kpis.total_spend ?? 0, cur, locale)}`,
                  },
                  {
                    label: includeAmort
                      ? isFr
                        ? "Coût complet / tasse"
                        : "Full cost / cup"
                      : isFr
                        ? "Coût direct / tasse"
                        : "Direct cost / cup",
                    value: formatCurrency(kpis.avg_cup_cost, cur, locale),
                    sub:
                      kpis.avg_direct_cup_cost != null && kpis.avg_full_cup_cost != null
                        ? `${isFr ? "Direct" : "Direct"} ${formatCurrency(kpis.avg_direct_cup_cost, cur, locale)} · ${isFr ? "Complet" : "Full"} ${formatCurrency(kpis.avg_full_cup_cost, cur, locale)}`
                        : null,
                  },
                  {
                    label: isFr ? "Tasses & grains (période)" : "Cups & beans (period)",
                    value: `${kpis.cups_prepared ?? 0}`,
                    sub: `${kpis.grams_consumed ?? 0} g ${isFr ? "consommés" : "brewed"}`,
                  },
                ].map((item, idx) => (
                  <div
                    key={item.label}
                    className={`px-4 sm:px-5 py-4 ${idx >= 2 ? "border-t lg:border-t-0" : ""} ${idx % 2 === 1 ? "border-l" : ""} ${idx > 0 ? "lg:border-l" : ""}`}
                    style={{ borderColor: "var(--border-subtle)" }}
                  >
                    <div className="text-[11px]" style={{ color: "var(--text-muted)" }}>
                      {item.label}
                    </div>
                    <div className="font-telemetry text-xl sm:text-2xl font-semibold mt-1 tracking-tight">
                      {item.value}
                    </div>
                    {item.sub && (
                      <div className="text-[11px] mt-1 font-telemetry" style={{ color: "var(--text-secondary)" }}>
                        {item.sub}
                      </div>
                    )}
                  </div>
                ))}
              </div>

              {/* Monthly Budget Progress & Alert */}
              {kpis.monthly_budget != null && kpis.monthly_budget > 0 && (
                <Card className="flex flex-col gap-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="eyebrow">{isFr ? "Budget mensuel" : "Monthly budget"}</span>
                      {kpis.monthly_alert === "exceeded" && (
                        <Badge tone="danger">
                          <AlertTriangle className="w-3 h-3" />
                          {isFr ? "Budget dépassé" : "Budget exceeded"}
                        </Badge>
                      )}
                      {kpis.monthly_alert === "warning" && (
                        <Badge tone="warm">{isFr ? "Proche du plafond" : "Near limit"}</Badge>
                      )}
                      {kpis.monthly_alert === "projected_exceeded" && (
                        <Badge tone="warm">{isFr ? "Risque dépassement fin de mois" : "Projected to exceed"}</Badge>
                      )}
                    </div>
                    <span className="font-telemetry text-sm font-semibold">
                      {formatCurrency(kpis.month_spend, cur, locale)} / {formatCurrency(kpis.monthly_budget, cur, locale)}
                    </span>
                  </div>
                  <div className="h-2.5 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-subtle)" }}>
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${Math.min(100, kpis.monthly_pct ?? 0)}%`,
                        backgroundColor:
                          kpis.monthly_alert === "exceeded"
                            ? "var(--danger)"
                            : kpis.monthly_alert
                              ? "var(--accent-warm)"
                              : "var(--accent-sage)",
                      }}
                    />
                  </div>
                  <div className="flex flex-wrap justify-between gap-2 text-xs" style={{ color: "var(--text-secondary)" }}>
                    <span>
                      {kpis.monthly_remaining >= 0
                        ? `${isFr ? "Budget restant" : "Remaining"} : ${formatCurrency(kpis.monthly_remaining, cur, locale)}`
                        : `${isFr ? "Dépassement" : "Over budget"} : ${formatCurrency(Math.abs(kpis.monthly_remaining), cur, locale)}`}
                    </span>
                    <span className="font-telemetry">
                      {isFr ? "Prévision fin de mois" : "End-of-month forecast"} :{" "}
                      {formatCurrency(kpis.projected_month_end_spend, cur, locale)}
                    </span>
                  </div>
                </Card>
              )}

              {/* Dedicated Price & Cost per Coffee Ledger */}
              <Card className="flex flex-col gap-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Coffee className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                    <h2 className="font-editorial text-xl font-medium">
                      {isFr ? "Prix & coût par café" : "Price & cost per coffee"}
                    </h2>
                  </div>
                  <Badge tone="neutral" className="font-telemetry">
                    {coffeePrices.length} {isFr ? "café(s) chiffré(s)" : "priced coffee(s)"}
                  </Badge>
                </div>

                {coffeePrices.length === 0 ? (
                  <p className="text-xs leading-relaxed" style={{ color: "var(--text-muted)" }}>
                    {isFr
                      ? "Renseignez le prix et le poids de vos paquets dans Mes cafés pour comparer le prix au kilo et le coût par tasse de chaque café."
                      : "Enter bag prices and weights in My coffees to compare price per kg and cup cost across your beans."}
                  </p>
                ) : (
                  <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                    {coffeePrices.map((c) => {
                      const cCur = (c.currency as string) || cur;
                      const cupValue = c.avg_cup_cost ?? c.est_cup_cost_18g;
                      const isEstCup = c.avg_cup_cost == null && c.est_cup_cost_18g != null;
                      return (
                        <Link
                          key={c.coffee_id}
                          to={`/coffees/${c.coffee_id}`}
                          className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 hover:bg-[var(--bg-subtle)]/45 -mx-2 px-2 rounded-xl transition-colors"
                          style={{ borderColor: "var(--border-subtle)" }}
                        >
                          <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span className="font-semibold text-sm truncate">{c.name}</span>
                              {c.status === "active" && (
                                <Badge tone="olive">{t("coffees.statuses.active")}</Badge>
                              )}
                            </div>
                            <div className="text-xs mt-0.5 truncate" style={{ color: "var(--text-muted)" }}>
                              {[
                                c.roaster,
                                c.origin,
                                `${c.bags_count} ${isFr ? "lot(s)" : "bag(s)"}`,
                                c.cups > 0 ? `${c.cups} ${isFr ? "tasse(s)" : "cup(s)"}` : null,
                                c.avg_rating != null ? `★ ${c.avg_rating}/10` : null,
                              ]
                                .filter(Boolean)
                                .join(" · ")}
                            </div>
                          </div>

                          <div className="grid grid-cols-3 sm:flex sm:items-center gap-3 sm:gap-5 font-telemetry text-xs shrink-0">
                            <div className="sm:text-right">
                              <div className="font-semibold text-sm" style={{ color: "var(--text-primary)" }}>
                                {formatCurrency(c.latest_bag_price, cCur, locale)}
                              </div>
                              <div className="text-[10px]" style={{ color: "var(--text-muted)" }}>
                                {c.latest_bag_weight_g ? `${c.latest_bag_weight_g} g` : isFr ? "paquet" : "bag"}
                              </div>
                            </div>
                            <div className="sm:text-right">
                              <div className="font-semibold text-sm" style={{ color: "var(--accent-warm)" }}>
                                {c.price_per_kg != null
                                  ? `${formatCurrency(c.price_per_kg, cCur, locale)}/kg`
                                  : "—"}
                              </div>
                              <div className="text-[10px]" style={{ color: "var(--text-muted)" }}>
                                {isFr ? "au kilo" : "per kg"}
                              </div>
                            </div>
                            <div className="text-right">
                              <div className="font-semibold text-sm" style={{ color: "var(--accent-sage)" }}>
                                {cupValue != null
                                  ? `${isEstCup ? "~" : ""}${formatCurrency(cupValue, cCur, locale)}`
                                  : "—"}
                              </div>
                              <div className="text-[10px]" style={{ color: "var(--text-muted)" }}>
                                {isEstCup
                                  ? isFr
                                    ? "est. 18 g"
                                    : "est. 18 g"
                                  : isFr
                                    ? "/ tasse"
                                    : "/ cup"}
                              </div>
                            </div>
                          </div>
                        </Link>
                      );
                    })}
                  </div>
                )}
              </Card>

              {/* Charts Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <Card className="flex flex-col gap-3">
                  <div className="flex items-center justify-between">
                    <h2 className="font-editorial text-xl font-medium">
                      {isFr ? "Évolution des dépenses" : "Spending trend"}
                    </h2>
                    <Badge tone="neutral">{formatCurrency(kpis.period_spend ?? 0, cur, locale)}</Badge>
                  </div>
                  {spendSeries.length === 0 ? (
                    <p className="text-xs py-12 text-center" style={{ color: "var(--text-muted)" }}>
                      {isFr
                        ? "Enregistrez un achat ou ajoutez le prix de vos paquets pour visualiser l'évolution."
                        : "Log an expense or coffee bag price to chart spending over time."}
                    </p>
                  ) : (
                    <div className="h-56 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={spendSeries}>
                          <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                          <XAxis dataKey="month" tick={{ fontSize: 11, fill: "var(--text-muted)" }} />
                          <YAxis tick={{ fontSize: 11, fill: "var(--text-muted)" }} />
                          <Tooltip
                            cursor={{ fill: "rgba(181, 97, 44, 0.14)" }}
                            formatter={(value: unknown) => [
                              formatCurrency(Number(value), cur, locale),
                              isFr ? "Dépenses" : "Spend",
                            ]}
                            contentStyle={{
                              backgroundColor: "var(--bg-surface)",
                              borderColor: "var(--border-strong)",
                              color: "var(--text-primary)",
                              borderRadius: 12,
                              fontSize: 12,
                            }}
                            labelStyle={{ color: "var(--text-secondary)" }}
                            itemStyle={{ color: "var(--text-primary)" }}
                          />
                          <Bar dataKey="amount" fill="#B5612C" radius={[6, 6, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </Card>

                <Card className="flex flex-col gap-3">
                  <h2 className="font-editorial text-xl font-medium">
                    {isFr ? "Répartition par catégorie" : "Category breakdown"}
                  </h2>
                  {categoryBreakdown.length === 0 ? (
                    <p className="text-xs py-12 text-center" style={{ color: "var(--text-muted)" }}>
                      {isFr ? "Aucune dépense sur cette période." : "No expenses in this period."}
                    </p>
                  ) : (
                    <div className="flex flex-col gap-4">
                      <div className="h-44 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={categoryBreakdown}
                              dataKey="amount"
                              nameKey="category"
                              innerRadius={40}
                              outerRadius={70}
                              paddingAngle={2}
                            >
                              {categoryBreakdown.map((entry) => (
                                <Cell
                                  key={entry.category}
                                  fill={CATEGORY_COLORS[entry.category] || "#8A7B6E"}
                                />
                              ))}
                            </Pie>
                            <Tooltip
                              formatter={(value: unknown, name: unknown) => [
                                formatCurrency(Number(value), cur, locale),
                                catLabel(String(name ?? "")),
                              ]}
                              contentStyle={{
                                backgroundColor: "var(--bg-surface)",
                                borderColor: "var(--border-strong)",
                                color: "var(--text-primary)",
                                borderRadius: 12,
                                fontSize: 12,
                              }}
                              itemStyle={{ color: "var(--text-primary)" }}
                            />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                      <div className="flex flex-col gap-2 min-w-0">
                        {categoryBreakdown.map((entry) => (
                          <div key={entry.category} className="flex items-center justify-between gap-3 text-xs">
                            <span className="inline-flex items-center gap-2 min-w-0">
                              <span
                                className="w-2.5 h-2.5 rounded-full shrink-0"
                                style={{ backgroundColor: CATEGORY_COLORS[entry.category] || "#8A7B6E" }}
                              />
                              <span className="truncate">{catLabel(entry.category)}</span>
                            </span>
                            <span className="font-telemetry shrink-0 font-medium">
                              {formatCurrency(entry.amount, cur, locale)} ({entry.share_pct}%)
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </Card>
              </div>

              {/* Best Value-for-Money Coffees & Origins */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <Card className="flex flex-col gap-3">
                  <div className="flex items-center gap-2">
                    <Scale className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                    <h2 className="font-editorial text-xl font-medium">
                      {isFr ? "Meilleur rapport qualité-prix (cafés)" : "Best value coffees"}
                    </h2>
                  </div>
                  {bestCoffees.length === 0 ? (
                    <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                      {isFr
                        ? "Notez vos extractions avec un paquet chiffré pour classer vos meilleurs rapports plaisir-prix."
                        : "Rate extractions from priced bags to rank your top value-for-money coffees."}
                    </p>
                  ) : (
                    <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                      {bestCoffees.map((c) => (
                        <div key={c.name} className="py-2.5 flex items-center justify-between gap-3 text-xs">
                          <div className="min-w-0">
                            <div className="font-semibold truncate">{c.name}</div>
                            <div style={{ color: "var(--text-muted)" }}>
                              {[c.roaster, c.origin, `${c.cups} ${isFr ? "tasses" : "cups"}`].filter(Boolean).join(" · ")}
                            </div>
                          </div>
                          <div className="text-right font-telemetry shrink-0">
                            <div className="font-semibold">{c.avg_rating}/10</div>
                            <div style={{ color: "var(--accent-sage)" }}>
                              {formatCurrency(c.avg_cup_cost, cur, locale)}/{isFr ? "tasse" : "cup"}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </Card>

                <Card className="flex flex-col gap-3">
                  <div className="flex items-center gap-2">
                    <Sparkles className="w-4 h-4" style={{ color: "var(--accent-sage)" }} />
                    <h2 className="font-editorial text-xl font-medium">
                      {isFr ? "Rapport qualité-prix par origine" : "Value by origin"}
                    </h2>
                  </div>
                  {bestOrigins.length === 0 ? (
                    <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                      {isFr
                        ? "Renseignez le pays d'origine de vos cafés pour comparer le rapport qualité-prix entre terroirs."
                        : "Add origin countries on your coffees to compare value across producing regions."}
                    </p>
                  ) : (
                    <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                      {bestOrigins.map((o) => (
                        <div key={o.origin} className="py-2.5 flex items-center justify-between gap-3 text-xs">
                          <div>
                            <div className="font-semibold">{o.origin}</div>
                            <div style={{ color: "var(--text-muted)" }}>
                              {o.cups} {isFr ? "extractions" : "brews"}
                            </div>
                          </div>
                          <div className="text-right font-telemetry">
                            <div className="font-semibold">{o.avg_rating}/10</div>
                            <div style={{ color: "var(--accent-sage)" }}>
                              {formatCurrency(o.avg_cup_cost, cur, locale)}/{isFr ? "tasse" : "cup"}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </Card>
              </div>
            </div>
          )}

          {/* ==================== TAB 2: EXPENSES LEDGER ==================== */}
          {tab === "expenses" && (
            <div className="flex flex-col gap-4">
              <div className="flex flex-col sm:flex-row gap-3">
                <Input
                  placeholder={isFr ? "Rechercher un produit, torréfacteur, vendeur…" : "Search product, vendor, notes…"}
                  value={searchExp}
                  onChange={(e) => setSearchExp(e.target.value)}
                />
                <Select value={catFilter} onChange={(e) => setCatFilter(e.target.value)} className="sm:max-w-xs">
                  <option value="">{isFr ? "Toutes les catégories" : "All categories"}</option>
                  {CATEGORIES.map((c) => (
                    <option key={c.value} value={c.value}>
                      {isFr ? c.fr : c.en}
                    </option>
                  ))}
                </Select>
              </div>

              {expenses.length === 0 ? (
                <EmptyState
                  icon={<Wallet className="w-5 h-5" />}
                  title={isFr ? "Aucune dépense enregistrée" : "No expenses recorded yet"}
                  description={
                    isFr
                      ? "Ajoutez un achat manuel ou cliquez sur « Synchroniser » pour récupérer automatiquement les prix de vos paquets de café et de votre matériel."
                      : "Add a purchase manually or sync prices automatically from your coffee bags and equipment."
                  }
                  action={
                    <>
                      <Button variant="secondary" onClick={() => syncMutation.mutate()}>
                        <RefreshCw className="w-4 h-4" />
                        {isFr ? "Synchroniser le catalogue" : "Sync catalog"}
                      </Button>
                      <Button
                        onClick={() => {
                          resetExpenseForm();
                          setExpenseModal(true);
                        }}
                      >
                        <Plus className="w-4 h-4" />
                        {isFr ? "Ajouter une dépense" : "Add expense"}
                      </Button>
                    </>
                  }
                />
              ) : (
                <div className="surface-card rounded-2xl divide-y overflow-hidden" style={{ borderColor: "var(--border-subtle)" }}>
                  {expenses.map((exp: Record<string, any>) => {
                    const receiptUrl = getUploadUrl(exp.receipt_photo_id);
                    const isSynced = Boolean(
                      exp.coffee_bag_id || exp.machine_id || exp.grinder_id || exp.accessory_id
                    );
                    return (
                      <div
                        key={exp.id}
                        className="px-5 py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                        style={{ borderColor: "var(--border-subtle)" }}
                      >
                        <div className="flex items-start gap-3 min-w-0">
                          {receiptUrl && (
                            <a href={receiptUrl} target="_blank" rel="noreferrer" className="shrink-0">
                              <img
                                src={receiptUrl}
                                alt={exp.name}
                                className="w-11 h-11 rounded-xl object-cover border"
                                style={{ borderColor: "var(--border-subtle)" }}
                              />
                            </a>
                          )}
                          <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="font-semibold text-sm truncate">{exp.name}</span>
                              <Badge tone="neutral">{catLabel(exp.category)}</Badge>
                              {isSynced && (
                                <Badge tone="olive">{isFr ? "Synchronisé" : "Auto-synced"}</Badge>
                              )}
                            </div>
                            <div className="text-xs mt-1 flex flex-wrap gap-x-3 gap-y-0.5" style={{ color: "var(--text-muted)" }}>
                              <span className="font-telemetry">{exp.purchase_date}</span>
                              {exp.vendor && <span>{exp.vendor}</span>}
                              {exp.quantity && (
                                <span>
                                  {exp.quantity} {exp.unit || ""}
                                </span>
                              )}
                              {exp.notes && <span className="truncate max-w-xs">{exp.notes}</span>}
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center justify-between sm:justify-end gap-2 shrink-0">
                          <span className="font-telemetry text-base font-semibold">
                            {formatCurrency(exp.price, exp.currency || cur, locale)}
                          </span>
                          <Button size="sm" variant="ghost" onClick={() => openEditExpense(exp)}>
                            {isFr ? "Modifier" : "Edit"}
                          </Button>
                          <Button
                            size="sm"
                            variant="ghost"
                            aria-label={t("app.delete")}
                            onClick={() => deleteExpenseMutation.mutate(exp.id)}
                          >
                            <Trash2 className="w-4 h-4" style={{ color: "var(--danger)" }} />
                          </Button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {/* ==================== TAB 3: COFFEE SHOP COMPARISON & ROI ==================== */}
          {tab === "cafe_roi" && (
            <div className="flex flex-col gap-6">
              {/* Savings Hero */}
              <section className="surface-hero rounded-3xl p-6 sm:p-7 flex flex-col gap-5">
                <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
                  <div>
                    <span className="text-[11px] font-semibold uppercase tracking-[0.14em]" style={{ color: "#DF9E64" }}>
                      {isFr ? "Économies estimées à domicile" : "Estimated home brewing savings"}
                    </span>
                    <div className="font-telemetry text-3xl sm:text-4xl font-semibold mt-2">
                      {formatCurrency(cafe.all_time_savings ?? 0, cur, locale)}
                    </div>
                    <p className="text-xs mt-1" style={{ color: "var(--text-on-espresso-muted)" }}>
                      {isFr
                        ? `Sur la période active : ${formatCurrency(cafe.savings_direct_period ?? 0, cur, locale)} économisés (${cafe.comparable_cups_period ?? 0} boissons chiffrées comparées à ${formatCurrency(cafe.cafe_equivalent_period ?? 0, cur, locale)} en coffee shop).`
                        : `Current period: ${formatCurrency(cafe.savings_direct_period ?? 0, cur, locale)} saved (${cafe.comparable_cups_period ?? 0} costed cups vs ${formatCurrency(cafe.cafe_equivalent_period ?? 0, cur, locale)} at cafés).`}
                    </p>
                  </div>
                  {cafe.avg_saving_per_cup != null && (
                    <div className="rounded-2xl px-4 py-3 bg-white/8 border border-white/15">
                      <div className="text-[11px]" style={{ color: "var(--text-on-espresso-muted)" }}>
                        {isFr ? "Économie moyenne / tasse" : "Avg saving / cup"}
                      </div>
                      <div className="font-telemetry text-xl font-semibold text-[#DF9E64]">
                        +{formatCurrency(cafe.avg_saving_per_cup, cur, locale)}
                      </div>
                    </div>
                  )}
                </div>

                {cafe.savings_goal != null && cafe.savings_goal > 0 && (
                  <div className="pt-3 border-t border-white/10 flex flex-col gap-2">
                    <div className="flex justify-between text-xs">
                      <span>
                        {isFr ? "Objectif d'économies" : "Savings goal"}
                        {cafe.savings_goal_label ? ` — ${cafe.savings_goal_label}` : ""}
                      </span>
                      <span className="font-telemetry">
                        {formatCurrency(cafe.all_time_savings ?? 0, cur, locale)} /{" "}
                        {formatCurrency(cafe.savings_goal, cur, locale)} ({cafe.savings_goal_pct ?? 0}%)
                      </span>
                    </div>
                    <div className="h-2 rounded-full overflow-hidden bg-white/15">
                      <div
                        className="h-full rounded-full"
                        style={{ width: `${cafe.savings_goal_pct ?? 0}%`, backgroundColor: "#7EA988" }}
                      />
                    </div>
                  </div>
                )}
              </section>

              {/* Equipment Break-even ROI */}
              <Card className="flex flex-col gap-4">
                <div className="flex items-center justify-between gap-2">
                  <div>
                    <h2 className="font-editorial text-xl font-medium">
                      {isFr ? "Rentabilisation du matériel" : "Equipment break-even ROI"}
                    </h2>
                    <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>
                      {isFr
                        ? "Estimation du nombre de tasses nécessaires pour amortir chaque machine ou moulin."
                        : "Estimated cups required to break even on each espresso machine or grinder."}
                    </p>
                  </div>
                </div>

                {equipmentRoi.length === 0 ? (
                  <p className="text-xs" style={{ color: "var(--text-muted)" }}>
                    {isFr
                      ? "Renseignez le prix d'achat de votre machine ou de votre moulin (dans Matériel ou dans Dépenses) pour suivre son amortissement."
                      : "Enter a purchase price on your machine or grinder (in Equipment or Expenses) to track break-even progress."}
                  </p>
                ) : (
                  <div className="flex flex-col gap-4">
                    {equipmentRoi.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-2xl p-4 border flex flex-col gap-2.5"
                        style={{ backgroundColor: "var(--bg-subtle)", borderColor: "var(--border-subtle)" }}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <Coffee className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
                            <span className="font-semibold text-sm">{item.name}</span>
                            <Badge tone={item.amortized ? "olive" : "neutral"}>
                              {item.amortized
                                ? isFr
                                  ? "Rentabilisé !"
                                  : "Paid off!"
                                : `${item.progress_pct}%`}
                            </Badge>
                          </div>
                          <span className="font-telemetry text-sm font-semibold">
                            {formatCurrency(item.purchase_price, cur, locale)}
                          </span>
                        </div>
                        <div className="h-2 rounded-full overflow-hidden" style={{ backgroundColor: "var(--bg-surface)" }}>
                          <div
                            className="h-full rounded-full"
                            style={{
                              width: `${item.progress_pct}%`,
                              backgroundColor: item.amortized ? "var(--accent-sage)" : "var(--accent-warm)",
                            }}
                          />
                        </div>
                        <div className="flex flex-wrap justify-between gap-2 text-xs font-telemetry" style={{ color: "var(--text-secondary)" }}>
                          <span>
                            {item.cups_logged} / {item.cups_to_breakeven ?? "—"} {isFr ? "tasses" : "cups"}
                          </span>
                          <span>
                            {item.cups_remaining != null && item.cups_remaining > 0
                              ? `${item.cups_remaining} ${isFr ? "tasses restantes estimées" : "est. cups left"}`
                              : item.actual_cost_per_cup != null
                                ? `${formatCurrency(item.actual_cost_per_cup, cur, locale)}/${isFr ? "tasse à ce jour" : "cup to date"}`
                                : ""}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </Card>

              {/* Customizable Coffee Shop Prices */}
              <Card>
                <h2 className="font-editorial text-xl font-medium mb-1">
                  {isFr ? "Prix moyens en coffee shop" : "Coffee shop benchmark prices"}
                </h2>
                <p className="text-xs mb-4" style={{ color: "var(--text-secondary)" }}>
                  {isFr
                    ? "Personnalisez le tarif habituel de vos boissons à l'extérieur (y compris vos boissons personnalisées)."
                    : "Customize typical café prices in your area, including your own custom drinks."}
                </p>
                <form onSubmit={handleSaveCafePrices} className="flex flex-col gap-4">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {Object.entries(cafePrices).map(([drinkKey, val]) => {
                      const label =
                        DEFAULT_DRINK_LABELS[drinkKey]?.[isFr ? "fr" : "en"] ||
                        drinkKey.replace(/_/g, " ");
                      return (
                        <Field key={drinkKey} label={label}>
                          <Input
                            type="number"
                            step="0.05"
                            min="0"
                            value={val}
                            onChange={(e) =>
                              setCafePrices((prev) => ({ ...prev, [drinkKey]: e.target.value }))
                            }
                          />
                        </Field>
                      );
                    })}
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end pt-2 border-t" style={{ borderColor: "var(--border-subtle)" }}>
                    <Field label={isFr ? "Ajouter une boisson personnalisée" : "Add custom drink"}>
                      <Input
                        placeholder={isFr ? "ex. Iced Matcha Latte" : "e.g. Iced Oat Latte"}
                        value={newDrinkName}
                        onChange={(e) => setNewDrinkName(e.target.value)}
                      />
                    </Field>
                    <Field label={`${isFr ? "Prix" : "Price"} (${cur})`}>
                      <Input
                        type="number"
                        step="0.05"
                        min="0"
                        placeholder="4.50"
                        value={newDrinkPrice}
                        onChange={(e) => setNewDrinkPrice(e.target.value)}
                      />
                    </Field>
                    <Button type="submit" disabled={saveSettingsMutation.isPending}>
                      {isFr ? "Enregistrer les tarifs" : "Save café prices"}
                    </Button>
                  </div>
                </form>
              </Card>

              {/* Transparent Assumptions */}
              {Array.isArray(cafe.assumptions) && cafe.assumptions.length > 0 && (
                <Card className="flex flex-col gap-2" style={{ borderLeft: "3px solid var(--accent-sage)" }}>
                  <div className="eyebrow" style={{ color: "var(--accent-sage)" }}>
                    {isFr ? "Hypothèses transparentes des estimations" : "Transparent estimation assumptions"}
                  </div>
                  <ul className="text-xs list-disc pl-4 flex flex-col gap-1.5 leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                    {cafe.assumptions.map((line: string, i: number) => (
                      <li key={i}>{line}</li>
                    ))}
                  </ul>
                </Card>
              )}
            </div>
          )}

          {/* ==================== TAB 4: BUDGET GOALS & CSV EXPORT ==================== */}
          {tab === "goals" && (
            <div className="flex flex-col gap-6">
              <Card>
                <h2 className="font-editorial text-xl font-medium mb-4">
                  {isFr ? "Objectifs budgétaires & paramètres de calcul" : "Budget targets & cost settings"}
                </h2>
                <form onSubmit={handleSaveSettings} className="flex flex-col gap-4">
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    <Field label={isFr ? "Devise" : "Currency"}>
                      <Select value={currency} onChange={(e) => setCurrency(e.target.value)}>
                        <option value="EUR">EUR (€)</option>
                        <option value="USD">USD ($)</option>
                        <option value="GBP">GBP (£)</option>
                        <option value="CHF">CHF</option>
                        <option value="CAD">CAD ($)</option>
                      </Select>
                    </Field>
                    <Field label={isFr ? "Budget mensuel" : "Monthly budget"}>
                      <Input
                        type="number"
                        step="1"
                        min="0"
                        placeholder="60"
                        value={monthlyBudget}
                        onChange={(e) => setMonthlyBudget(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Budget annuel" : "Annual budget"}>
                      <Input
                        type="number"
                        step="10"
                        min="0"
                        placeholder="700"
                        value={annualBudget}
                        onChange={(e) => setAnnualBudget(e.target.value)}
                      />
                    </Field>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <Field label={isFr ? "Objectif d'économies" : "Savings goal"}>
                      <Input
                        type="number"
                        step="10"
                        min="0"
                        placeholder="300"
                        value={savingsGoal}
                        onChange={(e) => setSavingsGoal(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Intitulé de l'objectif" : "Goal label"}>
                      <Input
                        placeholder={isFr ? "ex. Amortir le moulin / Futur upgrade" : "e.g. Pay off grinder"}
                        value={savingsGoalLabel}
                        onChange={(e) => setSavingsGoalLabel(e.target.value)}
                      />
                    </Field>
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                    <Field label={isFr ? "Lait défaut / tasse" : "Default milk / cup"}>
                      <Input
                        type="number"
                        step="0.05"
                        min="0"
                        value={defaultMilkCost}
                        onChange={(e) => setDefaultMilkCost(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Consommable / tasse" : "Consumable / cup"}>
                      <Input
                        type="number"
                        step="0.01"
                        min="0"
                        value={defaultConsCost}
                        onChange={(e) => setDefaultConsCost(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Amort. machine (tasses)" : "Machine amort. (cups)"}>
                      <Input
                        type="number"
                        step="100"
                        min="50"
                        value={machineAmortShots}
                        onChange={(e) => setMachineAmortShots(e.target.value)}
                      />
                    </Field>
                    <Field label={isFr ? "Amort. moulin (tasses)" : "Grinder amort. (cups)"}>
                      <Input
                        type="number"
                        step="100"
                        min="50"
                        value={grinderAmortShots}
                        onChange={(e) => setGrinderAmortShots(e.target.value)}
                      />
                    </Field>
                  </div>

                  <div className="flex justify-end">
                    <Button type="submit" disabled={saveSettingsMutation.isPending}>
                      {t("app.save")}
                    </Button>
                  </div>
                </form>
              </Card>

              {/* CSV Exports */}
              <Card className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h2 className="font-editorial text-xl font-medium">
                    {isFr ? "Exporter vos données financières (CSV)" : "Export financial data (CSV)"}
                  </h2>
                  <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>
                    {isFr
                      ? "Téléchargez le journal complet de vos dépenses ou le résumé statistique compatible Excel / LibreOffice."
                      : "Download your full expenses ledger or summary report ready for spreadsheets."}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2 shrink-0">
                  <a
                    href={api.getBudgetExpensesCsvUrl()}
                    download="baristapp-budget-expenses.csv"
                    className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
                    style={{
                      backgroundColor: "var(--bg-surface)",
                      color: "var(--text-primary)",
                      borderColor: "var(--border-strong)",
                    }}
                  >
                    <Download className="w-3.5 h-3.5" />
                    {isFr ? "Dépenses CSV" : "Expenses CSV"}
                  </a>
                  <a
                    href={api.getBudgetSummaryCsvUrl(period)}
                    download="baristapp-budget-summary.csv"
                    className="inline-flex items-center justify-center gap-2 min-h-9 px-3.5 text-xs font-medium rounded-full border hover:opacity-90"
                    style={{
                      backgroundColor: "var(--bg-surface)",
                      color: "var(--text-primary)",
                      borderColor: "var(--border-strong)",
                    }}
                  >
                    <Download className="w-3.5 h-3.5" />
                    {isFr ? "Statistiques CSV" : "Summary CSV"}
                  </a>
                </div>
              </Card>

              {/* Budget History */}
              {budgetHistory.length > 0 && (
                <Card className="flex flex-col gap-3">
                  <h2 className="font-editorial text-xl font-medium">
                    {isFr ? "Historique des budgets" : "Budget history"}
                  </h2>
                  <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
                    {budgetHistory.map((h) => (
                      <div key={h.id} className="py-2.5 flex items-center justify-between text-xs">
                        <div className="flex items-center gap-2">
                          <Badge tone={h.period_type === "monthly" ? "warm" : "olive"}>
                            {h.period_type === "monthly"
                              ? isFr
                                ? "Mensuel"
                                : "Monthly"
                              : isFr
                                ? "Annuel"
                                : "Annual"}
                          </Badge>
                          <span className="font-telemetry font-medium">{h.period_key}</span>
                        </div>
                        <span className="font-telemetry font-semibold">
                          {formatCurrency(h.budget_amount, h.currency || cur, locale)}
                        </span>
                      </div>
                    ))}
                  </div>
                </Card>
              )}
            </div>
          )}
        </>
      )}

      {/* Add / Edit Expense Modal */}
      <Modal
        open={expenseModal}
        onClose={() => setExpenseModal(false)}
        title={
          editingId
            ? isFr
              ? "Modifier la dépense"
              : "Edit expense"
            : isFr
              ? "Nouvelle dépense café"
              : "New coffee expense"
        }
      >
        <form onSubmit={handleSubmitExpense} className="flex flex-col gap-4">
          <Field label={isFr ? "Nom du produit" : "Product name"}>
            <Input
              required
              placeholder={isFr ? "ex. Lait d'avoine Barista ×6, Filtres V60…" : "e.g. Barista Oat Milk, V60 filters…"}
              value={expName}
              onChange={(e) => setExpName(e.target.value)}
            />
          </Field>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <Field label={isFr ? "Catégorie" : "Category"}>
              <Select value={expCat} onChange={(e) => setExpCat(e.target.value)}>
                {CATEGORIES.map((c) => (
                  <option key={c.value} value={c.value}>
                    {isFr ? c.fr : c.en}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label={`${isFr ? "Prix" : "Price"} (${cur})`}>
              <Input
                type="number"
                step="0.01"
                min="0"
                inputMode="decimal"
                required
                value={expPrice}
                onChange={(e) => setExpPrice(e.target.value)}
              />
            </Field>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            <Field label={isFr ? "Quantité" : "Quantity"}>
              <Input type="number" step="0.1" min="0.01" inputMode="decimal" value={expQty} onChange={(e) => setExpQty(e.target.value)} />
            </Field>
            <Field label={isFr ? "Unité" : "Unit"}>
              <Input placeholder="g / L / pcs" value={expUnit} onChange={(e) => setExpUnit(e.target.value)} />
            </Field>
            <div className="col-span-2 sm:col-span-1">
              <Field label={isFr ? "Date d'achat" : "Purchase date"}>
                <Input type="date" required value={expDate} onChange={(e) => setExpDate(e.target.value)} />
              </Field>
            </div>
          </div>

          <Field label={isFr ? "Vendeur / Torréfacteur" : "Vendor / Roaster"}>
            <Input
              placeholder={isFr ? "Optionnel" : "Optional"}
              value={expVendor}
              onChange={(e) => setExpVendor(e.target.value)}
            />
          </Field>

          <Field label={isFr ? "Notes" : "Notes"}>
            <Textarea
              placeholder={isFr ? "Notes facultatives…" : "Optional notes…"}
              value={expNotes}
              onChange={(e) => setExpNotes(e.target.value)}
            />
          </Field>

          <ImageUpload
            label={isFr ? "Photo ou justificatif (facultatif)" : "Receipt / photo (optional)"}
            photoId={expPhotoId}
            onChange={setExpPhotoId}
          />

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setExpenseModal(false)}>
              {t("app.cancel")}
            </Button>
            <Button type="submit" disabled={saveExpenseMutation.isPending}>
              {t("app.save")}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
