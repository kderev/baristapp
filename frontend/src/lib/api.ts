import type {
  AIProviderConfig,
  AITestConnectionResult,
  AcademyExam,
  AcademyExamResult,
  AcademyExercise,
  AcademyExerciseResult,
  AcademyOverview,
  AcademyQuizResult,
  AcademyReply,
  AcademySettings,
  Accessory,
  ActiveSession,
  AnnualWrapped,
  AppNotification,
  AuthSession,
  AuthStatus,
  BagScanResult,
  BaristaRecommendation,
  BudgetDashboard,
  BudgetExpenseResponse,
  BudgetSettingsResponse,
  CoachConversationDetail,
  CoachConversationSummary,
  Coffee,
  CoffeeBag,
  DashboardToday,
  DialInSession,
  Discovery,
  Extraction,
  ExtractionPrefill,
  Grinder,
  GrinderHistoryEntry,
  IntegrationPreferences,
  IntegrationTest,
  Machine,
  MaintenanceLogResponse,
  MaintenanceScheduleStatus,
  PassportCountry,
  PassportOverview,
  PassportRecommendations,
  Profile,
  Recipe,
  StatsOverview,
  TasteProfile,
  TastingEvaluation,
} from "./types";

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
    this.detail = detail;
  }
}

let currentCsrfToken: string | null = null;
let unauthorizedHandler: (() => void) | null = null;

export function setCsrfToken(token: string | null): void {
  currentCsrfToken = token;
}

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

export function getUploadUrl(photoId: string | null | undefined): string | null {
  if (!photoId) return null;
  return `/api/v1/uploads/${photoId}`;
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});

  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method) && currentCsrfToken) {
    headers.set("X-CSRF-Token", currentCsrfToken);
  }

  const response = await fetch(`/api/v1${path}`, {
    ...options,
    method,
    headers,
    credentials: "include",
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  let body: Record<string, unknown> | null = null;
  if (isJson) {
    try {
      body = (await response.json()) as Record<string, unknown>;
    } catch {
      body = null;
    }
  }

  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/auth/") && unauthorizedHandler) {
      unauthorizedHandler();
    }
    let detail = `HTTP ${response.status}`;
    if (body && typeof body.detail === "string") {
      detail = body.detail;
    } else if (
      body &&
      Array.isArray(body.detail) &&
      (body.detail[0] as { msg?: unknown } | undefined)?.msg
    ) {
      detail = String((body.detail[0] as { msg: unknown }).msg);
    }
    throw new ApiError(response.status, detail);
  }

  return body as T;
}

export const api = {
  // Auth
  getAuthStatus: () => request<AuthStatus>("/auth/status"),
  getMe: () => request<AuthSession>("/auth/me"),
  bootstrap: (payload: { email: string; password: string; display_name?: string; locale?: string }) =>
    request<AuthSession>("/auth/bootstrap", { method: "POST", body: JSON.stringify(payload) }),
  register: (payload: { email: string; password: string; display_name?: string; locale?: string }) =>
    request<AuthSession>("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload: { email: string; password: string }) =>
    request<AuthSession>("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  listSessions: () => request<ActiveSession[]>("/auth/sessions"),
  revokeSession: (id: string) => request<void>("/auth/sessions/" + encodeURIComponent(id), { method: "DELETE" }),
  changePassword: (current_password: string, new_password: string) =>
    request<void>("/auth/change-password", { method: "POST", body: JSON.stringify({ current_password, new_password }) }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
  deleteAccount: (payload: { password: string; confirm_text: string }) =>
    request<void>("/auth/account", { method: "DELETE", body: JSON.stringify(payload) }),

  // Profile & Onboarding
  getProfile: () => request<Profile>("/profile"),
  updateProfile: (payload: Partial<Profile>) =>
    request<Profile>("/profile", { method: "PATCH", body: JSON.stringify(payload) }),
  completeOnboarding: (payload: Record<string, unknown>) =>
    request<Profile>("/profile/onboarding", { method: "POST", body: JSON.stringify(payload) }),

  // Dashboard
  getTodayDashboard: () => request<DashboardToday>("/dashboard/today"),

  // Equipment
  listMachines: (includeArchived = false) =>
    request<Machine[]>(`/equipment/machines?include_archived=${includeArchived}`),
  createMachine: (payload: Record<string, unknown>) =>
    request<Machine>("/equipment/machines", { method: "POST", body: JSON.stringify(payload) }),
  updateMachine: (id: string, payload: Record<string, unknown>) =>
    request<Machine>(`/equipment/machines/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteMachine: (id: string) =>
    request<void>(`/equipment/machines/${id}`, { method: "DELETE" }),

  listGrinders: (includeArchived = false) =>
    request<Grinder[]>(`/equipment/grinders?include_archived=${includeArchived}`),
  createGrinder: (payload: Record<string, unknown>) =>
    request<Grinder>("/equipment/grinders", { method: "POST", body: JSON.stringify(payload) }),
  updateGrinder: (id: string, payload: Record<string, unknown>) =>
    request<Grinder>(`/equipment/grinders/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteGrinder: (id: string) =>
    request<void>(`/equipment/grinders/${id}`, { method: "DELETE" }),
  getGrinderHistory: (id: string) =>
    request<GrinderHistoryEntry[]>(`/equipment/grinders/${id}/settings-history`),

  listAccessories: (includeArchived = false) =>
    request<Accessory[]>(`/equipment/accessories?include_archived=${includeArchived}`),
  createAccessory: (payload: Record<string, unknown>) =>
    request<Accessory>("/equipment/accessories", { method: "POST", body: JSON.stringify(payload) }),
  updateAccessory: (id: string, payload: Record<string, unknown>) =>
    request<Accessory>(`/equipment/accessories/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteAccessory: (id: string) =>
    request<void>(`/equipment/accessories/${id}`, { method: "DELETE" }),

  // Coffees & Bags
  listCoffees: (params: Record<string, string | boolean | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "" && v !== false) qs.set(k, String(v));
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<Coffee[]>(`/coffees${suffix}`);
  },
  getCoffee: (id: string) => request<Coffee>(`/coffees/${id}`),
  createCoffee: (payload: Record<string, unknown>) =>
    request<Coffee>("/coffees", { method: "POST", body: JSON.stringify(payload) }),
  updateCoffee: (id: string, payload: Record<string, unknown>) =>
    request<Coffee>(`/coffees/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteCoffee: (id: string) =>
    request<void>(`/coffees/${id}`, { method: "DELETE" }),

  createCoffeeBag: (coffeeId: string, payload: Record<string, unknown>) =>
    request<CoffeeBag>(`/coffees/${coffeeId}/bags`, { method: "POST", body: JSON.stringify(payload) }),
  updateCoffeeBag: (bagId: string, payload: Record<string, unknown>) =>
    request<CoffeeBag>(`/coffees/bags/${bagId}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteCoffeeBag: (bagId: string) =>
    request<void>(`/coffees/bags/${bagId}`, { method: "DELETE" }),

  // Extractions
  listExtractions: (params: Record<string, string | number | boolean | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "" && v !== false) qs.set(k, String(v));
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<Extraction[]>(`/extractions${suffix}`);
  },
  getExtraction: (id: string) => request<Extraction>(`/extractions/${id}`),
  getExtractionPrefill: (coffeeId?: string) => {
    const qs = coffeeId ? `?coffee_id=${encodeURIComponent(coffeeId)}` : "";
    return request<ExtractionPrefill>(`/extractions/prefill${qs}`);
  },
  createExtraction: (payload: Record<string, unknown>) =>
    request<Extraction>("/extractions", { method: "POST", body: JSON.stringify(payload) }),
  updateExtraction: (id: string, payload: Record<string, unknown>) =>
    request<Extraction>(`/extractions/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  upsertTasting: (id: string, payload: TastingEvaluation) =>
    request<Extraction>(`/extractions/${id}/tasting`, { method: "PUT", body: JSON.stringify(payload) }),
  duplicateExtraction: (id: string) =>
    request<Extraction>(`/extractions/${id}/duplicate`, { method: "POST" }),
  compareExtractions: (ids: string[]) => {
    const qs = new URLSearchParams();
    ids.forEach((id) => qs.append("ids", id));
    return request<Extraction[]>(`/extractions/compare?${qs.toString()}`);
  },
  deleteExtraction: (id: string) =>
    request<void>(`/extractions/${id}`, { method: "DELETE" }),
  getExtractionRecommendation: (id: string) =>
    request<BaristaRecommendation>(`/extractions/${id}/recommendation`),

  // Dial-in Sessions
  listDialInSessions: (params: Record<string, string | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) qs.set(k, v);
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<DialInSession[]>(`/dial-in${suffix}`);
  },
  getDialInSession: (id: string) => request<DialInSession>(`/dial-in/${id}`),
  createDialInSession: (payload: Record<string, unknown>) =>
    request<DialInSession>("/dial-in", { method: "POST", body: JSON.stringify(payload) }),
  addDialInStep: (sessionId: string, payload: Record<string, unknown>) =>
    request<DialInSession>(`/dial-in/${sessionId}/steps`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateDialInSession: (id: string, payload: Record<string, unknown>) =>
    request<DialInSession>(`/dial-in/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteDialInSession: (id: string) =>
    request<void>(`/dial-in/${id}`, { method: "DELETE" }),

  // AI Providers, Coach & Bag Scanner
  getAIConfig: () => request<AIProviderConfig>("/ai/config"),
  updateAIConfig: (payload: Record<string, unknown>) =>
    request<AIProviderConfig>("/ai/config", { method: "PATCH", body: JSON.stringify(payload) }),
  testAIConnection: () =>
    request<AITestConnectionResult>("/ai/test-connection", { method: "POST" }),
  listConversations: () => request<CoachConversationSummary[]>("/ai/conversations"),
  getConversation: (id: string) => request<CoachConversationDetail>(`/ai/conversations/${id}`),
  deleteConversation: (id: string) =>
    request<void>(`/ai/conversations/${id}`, { method: "DELETE" }),
  askCoach: (payload: {
    conversation_id?: string | null;
    coffee_id?: string | null;
    message: string;
    include_context?: boolean;
  }) => request<CoachConversationDetail>("/ai/coach/ask", { method: "POST", body: JSON.stringify(payload) }),
  scanCoffeeBag: async (file: File, consentExternalAi: boolean) => {
    const form = new FormData();
    form.append("file", file);
    form.append("consent_external_ai", String(consentExternalAi));
    return request<BagScanResult>("/ai/scan-bag", { method: "POST", body: form });
  },

  // Phase 3: Stats, Taste Profile & Wrapped
  getStatsOverview: (params: Record<string, string | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) qs.set(k, v);
    });
    return request<StatsOverview>(`/stats/overview${qs.toString() ? `?${qs.toString()}` : ""}`);
  },
  getTasteProfile: () => request<TasteProfile>("/stats/taste-profile"),
  getAnnualWrapped: (year: number) => request<AnnualWrapped>(`/stats/wrapped?year=${year}`),

  // Phase 3: Recipes
  listRecipes: (category?: string) =>
    request<Recipe[]>(`/recipes${category ? `?category=${encodeURIComponent(category)}` : ""}`),
  createRecipe: (payload: Record<string, unknown>) =>
    request<Recipe>("/recipes", { method: "POST", body: JSON.stringify(payload) }),
  createRecipeFromExtraction: (extractionId: string) =>
    request<Recipe>(`/recipes/from-extraction/${extractionId}`, { method: "POST" }),
  deleteRecipe: (id: string) => request<void>(`/recipes/${id}`, { method: "DELETE" }),

  // Phase 3: Maintenance
  listMaintenanceSchedules: () => request<MaintenanceScheduleStatus[]>("/maintenance/schedules"),
  createMaintenanceSchedule: (payload: Record<string, unknown>) =>
    request<MaintenanceScheduleStatus>("/maintenance/schedules", { method: "POST", body: JSON.stringify(payload) }),
  deleteMaintenanceSchedule: (id: string) =>
    request<void>(`/maintenance/schedules/${id}`, { method: "DELETE" }),
  listMaintenanceLogs: () => request<MaintenanceLogResponse[]>("/maintenance/logs"),
  createMaintenanceLog: (payload: Record<string, unknown>) =>
    request<MaintenanceLogResponse>("/maintenance/logs", { method: "POST", body: JSON.stringify(payload) }),

  // Coffee Academy v2
  getAcademyLessons: () => request<AcademyOverview>("/academy/overview"),
  getAcademyOverview: () => request<AcademyOverview>("/academy/overview"),
  submitAcademyQuiz: (slug: string, answers: number[]) =>
    request<AcademyQuizResult>(`/academy/lessons/${slug}/submit-quiz`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    }),
  getAcademyLevelExam: (level: number) =>
    request<AcademyExam>(`/academy/levels/${level}/exam`),
  submitAcademyLevelExam: (level: number, answers: number[]) =>
    request<AcademyExamResult>(`/academy/levels/${level}/exam`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    }),
  startAcademyExercise: (exerciseId: string) =>
    request<AcademyExercise>(`/academy/exercises/${exerciseId}/start`, {
      method: "POST",
    }),
  completeAcademyExercise: (
    sessionId: string,
    payload: { user_reflection?: string | null; extraction_ids?: string[] }
  ) =>
    request<AcademyExerciseResult>(`/academy/exercises/sessions/${sessionId}/complete`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateAcademySettings: (payload: { weekly_goal_lessons: number | null }) =>
    request<AcademySettings>("/academy/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  askAcademyCoach: (payload: {
    mode:
      | "ask_lesson"
      | "alternative_explanation"
      | "custom_exercise"
      | "analyze_quiz_errors"
      | "review_plan";
    lesson_slug?: string | null;
    question?: string | null;
  }) =>
    request<AcademyReply>("/academy/coach", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Coffee Budget
  getBudgetDashboard: (params: Record<string, string | boolean | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "") qs.set(k, String(v));
    });
    return request<BudgetDashboard>(`/budget/dashboard${qs.toString() ? `?${qs.toString()}` : ""}`);
  },
  listBudgetExpenses: (params: Record<string, string | undefined> = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) qs.set(k, v);
    });
    return request<BudgetExpenseResponse[]>(`/budget/expenses${qs.toString() ? `?${qs.toString()}` : ""}`);
  },
  createBudgetExpense: (payload: Record<string, unknown>) =>
    request<BudgetExpenseResponse>("/budget/expenses", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateBudgetExpense: (id: string, payload: Record<string, unknown>) =>
    request<BudgetExpenseResponse>(`/budget/expenses/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  deleteBudgetExpense: (id: string) =>
    request<void>(`/budget/expenses/${id}`, { method: "DELETE" }),
  syncBudgetCatalog: () =>
    request<{ synced_bags: number; synced_equipment: number }>("/budget/sync-catalog", {
      method: "POST",
    }),
  getBudgetSettings: () => request<BudgetSettingsResponse>("/budget/settings"),
  updateBudgetSettings: (payload: Record<string, unknown>) =>
    request<BudgetSettingsResponse>("/budget/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  getBudgetExpensesCsvUrl: () => "/api/v1/budget/export/expenses.csv",
  getBudgetSummaryCsvUrl: (period = "year") =>
    `/api/v1/budget/export/summary.csv?period=${encodeURIComponent(period)}`,

  // Coffee Passport
  getPassportOverview: () => request<PassportOverview>("/passport/overview"),
  getPassportCountry: (code: string) =>
    request<PassportCountry>(`/passport/countries/${encodeURIComponent(code)}`),
  getPassportRecommendations: (useAi = false) =>
    request<PassportRecommendations>(`/passport/recommendations?use_ai=${useAi}`),
  addPassportCountryWishlist: (code: string) =>
    request<{ coffee_id: string; name: string; status: string }>(
      `/passport/countries/${encodeURIComponent(code)}/wishlist`,
      { method: "POST" }
    ),

  // Phase 3: Discovery
  getDiscovery: (mode: "match" | "explore") =>
    request<Discovery>(`/discovery?mode=${mode}`),
  saveDiscoveryWishlist: (profileId: string) =>
    request<{ coffee_id: string; name: string; status: string }>(`/discovery/wishlist/${profileId}`, {
      method: "POST",
    }),

  // Phase 4: Notifications, Data Portability & Integrations
  listNotifications: () => request<AppNotification[]>("/integrations/notifications"),
  getIntegrationPreferences: () => request<IntegrationPreferences>("/integrations/preferences"),
  updateIntegrationPreferences: (payload: Record<string, unknown>) =>
    request<IntegrationPreferences>("/integrations/preferences", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  testNtfy: () => request<IntegrationTest>("/integrations/test-ntfy", { method: "POST" }),
  testWebhook: () => request<IntegrationTest>("/integrations/test-webhook", { method: "POST" }),
  revokeHaToken: () => request<void>("/integrations/home-assistant/token", { method: "DELETE" }),
  generateHaToken: () =>
    request<{ token: string; hint: string; note: string }>("/integrations/home-assistant/token", {
      method: "POST",
    }),
  importFullData: (payload: Record<string, unknown>) =>
    request<Record<string, number>>("/data/import/full", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  shareRecipe: (recipeId: string) =>
    request<{ share_token: string; share_path: string }>(`/integrations/recipes/${recipeId}/share`, {
      method: "POST",
    }),

  // WebAuthn / Face ID Passkeys
  listPasskeys: () =>
    request<Array<{ id: string; device_name: string; created_at: string; last_used_at: string | null }>>(
      "/auth/passkeys"
    ),
  beginPasskeyRegistration: () =>
    request<{ challenge_token: string; options: Record<string, unknown> }>(
      "/auth/passkeys/register/options",
      { method: "POST" }
    ),
  finishPasskeyRegistration: (payload: {
    challenge_token: string;
    credential: Record<string, unknown>;
    device_name: string;
  }) =>
    request<{ id: string; device_name: string; created_at: string; last_used_at: string | null }>(
      "/auth/passkeys/register/verify",
      { method: "POST", body: JSON.stringify(payload) }
    ),
  deletePasskey: (id: string) =>
    request<void>(`/auth/passkeys/${id}`, { method: "DELETE" }),
  beginPasskeyLogin: (email?: string) =>
    request<{ challenge_token: string; options: Record<string, unknown> }>(
      "/auth/passkeys/login/options",
      { method: "POST", body: JSON.stringify({ email: email || null }) }
    ),
  finishPasskeyLogin: (payload: {
    challenge_token: string;
    credential: Record<string, unknown>;
  }) =>
    request<AuthSession>("/auth/passkeys/login/verify", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Automated SQLite WAL Backups (admin)
  listBackups: () =>
    request<{
      auto_backup_enabled: boolean;
      retention_count: number;
      backups: Array<{ filename: string; size_bytes: number; created_at: string }>;
    }>("/backups"),
  runBackupNow: () =>
    request<{ filename: string; size_bytes: number; created_at: string }>("/backups/run", {
      method: "POST",
    }),
  deleteBackup: (filename: string) =>
    request<void>(`/backups/${encodeURIComponent(filename)}`, { method: "DELETE" }),
  getBackupDownloadUrl: (filename: string) => `/api/v1/backups/${encodeURIComponent(filename)}/download`,

  // Uploads
  uploadImage: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<{ id: string; url: string; mime_type: string; size_bytes: number }>("/uploads", {
      method: "POST",
      body: form,
    });
  },
};
