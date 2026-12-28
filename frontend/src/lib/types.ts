export type ExperienceLevel = "beginner" | "amateur" | "enthusiast" | "experienced";
export type LocaleCode = "fr" | "en";
export type ThemeMode = "light" | "dark" | "system";
export type TimerConvention = "pump_start" | "first_drop" | "preinfusion_end" | "custom";

export type MachineType = "espresso_semi_auto" | "espresso_manual" | "espresso_auto" | "filter" | "other";
export type GrinderType = "manual" | "electric_single_dose" | "electric_hopper" | "integrated";
export type BurrType = "conical" | "flat" | "other";
export type AdjustmentType = "stepped" | "stepless";
export type AccessoryCategory =
  | "scale"
  | "tamper"
  | "wdt"
  | "distributor"
  | "puck_screen"
  | "portafilter"
  | "basket"
  | "milk_pitcher"
  | "water_filter"
  | "other";

export type CoffeeStatus = "in_stock" | "active" | "finished" | "wishlist";
export type BagStatus = "unopened" | "active" | "finished";
export type RoastLevel = "light" | "light_medium" | "medium" | "medium_dark" | "dark";

export type BrewMethod =
  | "espresso"
  | "ristretto"
  | "lungo"
  | "americano"
  | "v60"
  | "aeropress"
  | "chemex"
  | "french_press"
  | "moka"
  | "cold_brew"
  | "other";

export type PuckPrepQuality = "poor" | "average" | "good" | "excellent";
export type AcidityQuality = "pleasant_fruity" | "balanced" | "unpleasant_sharp";
export type BitternessQuality = "pleasant_cocoa" | "balanced" | "excessive_harsh";
export type MouthfeelType = "watery" | "silky" | "creamy" | "syrupy" | "astringent_dry";

export type AromaCategory =
  | "citrus"
  | "red_fruits"
  | "tropical_fruits"
  | "stone_fruits"
  | "floral"
  | "chocolate"
  | "nutty"
  | "caramel"
  | "spices"
  | "fermented"
  | "vegetal"
  | "roasted";

export interface AuthStatus {
  initialized: boolean;
  allow_registration: boolean;
  authenticated: boolean;
  has_passkeys?: boolean;
}

export interface PasskeySummary {
  id: string;
  device_name: string;
  created_at: string;
  last_used_at: string | null;
}

export interface UserSummary {
  id: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface AuthSession {
  user: UserSummary;
  csrf_token: string;
  onboarding_completed: boolean;
  display_name: string | null;
  locale: LocaleCode;
  theme: ThemeMode;
  last_seen_release?: string | null;
}

export interface Profile {
  user_id: string;
  display_name: string | null;
  experience_level: ExperienceLevel;
  goals: string[];
  preferred_methods: string[];
  preferred_drinks: string[];
  aroma_preferences: string[];
  preferred_roast_levels: string[];
  locale: LocaleCode;
  theme: ThemeMode;
  default_timer_convention: TimerConvention;
  onboarding_completed: boolean;
  last_seen_release?: string | null;
  updated_at: string;
}

export interface Machine {
  id: string;
  brand: string;
  model: string;
  machine_type: MachineType;
  portafilter_diameter_mm: number | null;
  compatible_baskets: string[];
  available_settings: Record<string, unknown>;
  temperature_options: string[];
  has_preinfusion: boolean | null;
  purchase_date: string | null;
  purchase_price?: number | null;
  purchase_currency?: string;
  amortization_shots?: number | null;
  photo_id: string | null;
  official_docs_url: string | null;
  technical_notes: string | null;
  is_default: boolean;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface Grinder {
  id: string;
  brand: string;
  model: string;
  grinder_type: GrinderType;
  burr_type: BurrType | null;
  burr_diameter_mm: number | null;
  adjustment_type: AdjustmentType | null;
  adjustment_unit: string | null;
  zero_point_reference: string | null;
  purchase_date: string | null;
  purchase_price?: number | null;
  purchase_currency?: string;
  amortization_shots?: number | null;
  photo_id: string | null;
  notes: string | null;
  is_default: boolean;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface GrinderHistoryEntry {
  extraction_id: string;
  extracted_at: string;
  coffee_name: string | null;
  method: string;
  grind_setting: string;
  unit: string | null;
  dose_g: number | null;
  yield_g: number | null;
  duration_s: number | null;
}

export interface Accessory {
  id: string;
  name: string;
  category: AccessoryCategory;
  brand: string | null;
  model: string | null;
  specs: string | null;
  purchase_date?: string | null;
  purchase_price?: number | null;
  purchase_currency?: string;
  amortization_shots?: number | null;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface CoffeeBag {
  id: string;
  coffee_id: string;
  roast_date: string | null;
  purchase_date: string | null;
  opened_date: string | null;
  finished_date: string | null;
  initial_weight_g: number | null;
  remaining_weight_g: number | null;
  price: number | null;
  currency: string;
  status: BagStatus;
  lot_notes: string | null;
  days_since_roast: number | null;
  estimated_remaining_cost: number | null;
  extraction_count: number;
  created_at: string;
  updated_at: string;
}

export interface Coffee {
  id: string;
  name: string;
  roaster: string | null;
  roaster_country?: string | null;
  origin_country: string | null;
  region: string | null;
  farm_or_producer: string | null;
  varietal: string | null;
  altitude: string | null;
  process: string | null;
  roast_level: RoastLevel | null;
  advertised_notes: string[];
  perceived_notes: string[];
  status: CoffeeStatus;
  is_favorite: boolean;
  personal_rating: number | null;
  comments: string | null;
  roaster_url: string | null;
  photo_id: string | null;
  bags: CoffeeBag[];
  extraction_count: number;
  avg_rating: number | null;
  best_rating: number | null;
  total_remaining_g: number | null;
  created_at: string;
  updated_at: string;
}

export interface TastingAroma {
  id?: string;
  category: AromaCategory;
  descriptor: string;
  intensity: number;
}

export interface TastingEvaluation {
  id?: string;
  extraction_id?: string;
  overall_rating: number | null;
  acidity: number | null;
  acidity_quality: AcidityQuality | null;
  bitterness: number | null;
  bitterness_quality: BitternessQuality | null;
  sweetness: number | null;
  body: number | null;
  mouthfeel: MouthfeelType | null;
  astringency: number | null;
  balance: number | null;
  finish_length: number | null;
  intensity: number | null;
  tasting_notes: string | null;
  aromas: TastingAroma[];
}

export interface ExtractionAccessory {
  accessory_id: string | null;
  accessory_name_snapshot: string;
}

export interface Extraction {
  id: string;
  extracted_at: string;
  coffee_id: string | null;
  coffee_bag_id: string | null;
  machine_id: string | null;
  grinder_id: string | null;
  coffee_name_snapshot: string | null;
  machine_name_snapshot: string | null;
  grinder_name_snapshot: string | null;
  grinder_unit_snapshot: string | null;
  method: BrewMethod;
  grind_setting: string | null;
  dose_g: number | null;
  yield_g: number | null;
  duration_s: number | null;
  timer_convention: TimerConvention;
  preinfusion_s: number | null;
  temperature_label: string | null;
  pressure_bar: number | null;
  basket_type: string | null;
  water_type?: string | null;
  puck_prep_quality: PuckPrepQuality | null;
  notes: string | null;
  photo_id: string | null;
  is_favorite: boolean;
  is_reference: boolean;
  brew_ratio: number | null;
  avg_flow_rate_g_s: number | null;
  estimated_cost: number | null;
  estimated_cost_currency: string | null;
  drink_type?: string | null;
  extra_ingredients_cost?: number | null;
  consumables_cost?: number | null;
  direct_cost?: number | null;
  full_cost?: number | null;
  academy_exercise_id?: string | null;
  accessories: ExtractionAccessory[];
  tasting: TastingEvaluation | null;
  created_at: string;
  updated_at: string;
}

export interface ExtractionPrefill {
  source: "last_coffee_extraction" | "last_extraction" | "defaults";
  coffee_id: string | null;
  coffee_bag_id: string | null;
  machine_id: string | null;
  grinder_id: string | null;
  grind_setting: string | null;
  dose_g: number | null;
  yield_g: number | null;
  method: BrewMethod;
  temperature_label: string | null;
  basket_type: string | null;
  water_type?: string | null;
  timer_convention: TimerConvention;
  accessory_ids: string[];
}

export interface ActiveCoffeeSummary {
  coffee_id: string;
  name: string;
  roaster: string | null;
  origin_country: string | null;
  photo_id: string | null;
  advertised_notes?: string[];
  active_bag_id: string | null;
  roast_date: string | null;
  days_since_roast: number | null;
  initial_weight_g: number | null;
  remaining_weight_g: number | null;
  estimated_remaining_shots: number | null;
  extraction_count: number;
  bag_price?: number | null;
  bag_currency?: string | null;
  price_per_kg?: number | null;
  estimated_cup_cost?: number | null;
}

export type RecommendationConfidence = "low" | "medium" | "high";
export type AdjustmentVariable =
  | "grind_between"
  | "steep_longer"
  | "steep_shorter"
  | "grind_finer"
  | "grind_coarser"
  | "yield_longer"
  | "yield_shorter"
  | "puck_prep"
  | "temperature_up"
  | "temperature_down"
  | "keep_recipe"
  | "log_tasting";

export interface BaristaRecommendation {
  engine: "deterministic_rules_v1";
  confidence: RecommendationConfidence;
  variable_to_change: AdjustmentVariable;
  observed: string;
  why: string;
  action: string;
  keep_constant: string[];
  expected_result: string;
  how_to_evaluate: string;
  next_target?: string | null;
  context_note?: string | null;
  missing_info: string[];
}

export type DialInStatus = "active" | "paused" | "completed";

export interface DialInStep {
  id: string;
  step_number: number;
  extraction_id: string | null;
  variable_changed: string | null;
  change_notes: string | null;
  extraction: Extraction | null;
  recommendation: BaristaRecommendation | null;
  created_at: string;
}

export interface DialInSession {
  id: string;
  coffee_id: string | null;
  coffee_bag_id: string | null;
  machine_id: string | null;
  grinder_id: string | null;
  coffee_name_snapshot: string | null;
  method: BrewMethod;
  status: DialInStatus;
  goal_notes: string | null;
  starting_dose_g: number | null;
  starting_yield_g: number | null;
  starting_grind_setting: string | null;
  reference_extraction_id: string | null;
  started_at: string;
  completed_at: string | null;
  steps: DialInStep[];
  latest_recommendation: BaristaRecommendation | null;
  created_at: string;
  updated_at: string;
}

export interface DashboardToday {
  display_name: string | null;
  onboarding_completed: boolean;
  has_equipment: boolean;
  has_coffees: boolean;
  has_extractions: boolean;
  active_coffee: ActiveCoffeeSummary | null;
  last_extraction: Extraction | null;
  best_extraction_for_active_coffee: Extraction | null;
  reference_extraction_for_active_coffee: Extraction | null;
  recent_extractions: Extraction[];
  progress: {
    total_extractions: number;
    extractions_last_7_days: number;
    total_coffees: number;
    avg_rating_last_7_days: number | null;
    avg_rating_overall: number | null;
  };
  factual_note_key: string | null;
  factual_note_params: Record<string, string | number>;
  today_recommendation: BaristaRecommendation | null;
  active_dial_in_session_id: string | null;
  budget_summary?: {
    currency: string;
    month_spend: number;
    monthly_budget: number | null;
    monthly_remaining: number | null;
    avg_cup_cost: number | null;
    all_time_savings: number;
  } | null;
  passport_summary?: {
    discovered_count: number;
    total_countries: number;
    global_progress_pct: number;
    latest_country_code: string | null;
    latest_country_name: string | null;
    latest_country_flag: string | null;
    latest_discovered_at: string | null;
  } | null;
  academy_summary?: {
    completed_lessons: number;
    total_lessons: number;
    total_xp: number;
    rank_title: string;
    due_reviews_count: number;
    next_lesson_slug: string | null;
    next_lesson_title: string | null;
    next_lesson_level: number | null;
  } | null;
}

export type AIProviderType =
  | "none"
  | "openai"
  | "anthropic"
  | "gemini"
  | "openrouter"
  | "ollama"
  | "openai_compatible";

export interface AIProviderConfig {
  enabled: boolean;
  provider: AIProviderType;
  model_name: string | null;
  api_base_url: string | null;
  has_api_key: boolean;
  key_hint: string | null;
  temperature: number;
  max_tokens: number;
  monthly_request_limit: number;
  requests_used_month: number;
  usage_month_key: string | null;
  share_profile_context: boolean;
  allow_image_scan_external: boolean;
}

export interface AITestConnectionResult {
  ok: boolean;
  provider: string;
  model: string | null;
  detail: string;
  latency_ms: number | null;
}

export interface CoachMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  provider_used: string | null;
  model_used: string | null;
  estimated_cost_usd: number | null;
  structured_metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface CoachConversationSummary {
  id: string;
  title: string;
  coffee_id: string | null;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface CoachConversationDetail {
  id: string;
  title: string;
  coffee_id: string | null;
  messages: CoachMessage[];
  created_at: string;
  updated_at: string;
}

export interface BagScanResult {
  used_provider: string;
  name: string | null;
  roaster: string | null;
  origin_country: string | null;
  region: string | null;
  varietal: string | null;
  process: string | null;
  altitude: string | null;
  roast_level: RoastLevel | null;
  advertised_notes: string[];
  roast_date: string | null;
  initial_weight_g: number | null;
  uncertain_fields: string[];
  notes: string | null;
  photo_id: string | null;
}

export interface ActiveSession {
  id: string;
  user_agent: string | null;
  created_at: string;
  last_seen_at: string;
  expires_at: string;
  current: boolean;
}

export interface BudgetExpenseResponse {
  id: string;
  name: string;
  category: string;
  price: number;
  currency: string;
  quantity: number;
  unit: string | null;
  purchase_date: string;
  vendor: string | null;
  notes: string | null;
  receipt_photo_id: string | null;
  coffee_bag_id: string | null;
  machine_id: string | null;
  grinder_id: string | null;
  accessory_id: string | null;
  amortization_shots: number | null;
  created_at: string;
  updated_at: string;
}

export interface BudgetSettingsResponse {
  currency: string;
  monthly_budget: number | null;
  annual_budget: number | null;
  savings_goal: number | null;
  savings_goal_label: string | null;
  include_amortization_default: boolean;
  default_machine_amortization_shots: number;
  default_grinder_amortization_shots: number;
  default_milk_cost: number;
  default_consumable_cost: number;
  cafe_prices: Record<string, number>;
  updated_at: string;
}

export interface MaintenanceScheduleStatus {
  id: string;
  task_type: string;
  title: string;
  equipment_kind: string;
  equipment_id: string | null;
  equipment_name_snapshot: string | null;
  interval_days: number | null;
  interval_extractions: number | null;
  last_performed_at: string | null;
  notes: string | null;
  days_since_last: number | null;
  extractions_since_last: number;
  is_due: boolean;
  due_reason: string | null;
}

export interface MaintenanceLogResponse {
  id: string;
  schedule_id: string | null;
  task_type: string;
  title: string;
  equipment_kind: string;
  equipment_id: string | null;
  equipment_name_snapshot: string | null;
  performed_at: string;
  next_due_date: string | null;
  notes: string | null;
}

export interface IntegrationPreferences {
  low_stock_enabled: boolean;
  low_stock_threshold_g: number;
  maintenance_enabled: boolean;
  dial_in_enabled: boolean;
  monthly_recap_enabled: boolean;
  ntfy_url: string | null;
  ntfy_topic: string | null;
  webhook_url: string | null;
  has_webhook_secret: boolean;
  has_ha_token: boolean;
  ha_token_hint: string | null;
}

export interface IntegrationTest {
  ok: boolean;
  status_code: number;
}

export interface AppNotification {
  category: string;
  severity: string;
  title: string;
  detail: string;
  link: string;
}

export interface Recipe {
  id: string;
  title: string;
  category: string;
  difficulty: string;
  description: string | null;
  ingredients: { name: string; amount: string }[];
  steps: { title: string; instruction: string; duration_s: number | null }[];
  tips: string | null;
  alternatives: string | null;
  equipment_needed: string[];
  is_builtin: boolean;
  is_favorite: boolean;
  source_extraction_id: string | null;
}

export interface StatsOverview {
  period: string;
  total_extractions: number;
  total_coffees_tasted: number;
  total_grams_brewed: number;
  avg_daily_extractions_active_days: number;
  monthly_spend: number;
  yearly_spend: number;
  avg_cup_cost: number | null;
  avg_rating: number | null;
  rating_consistency_stddev: number | null;
  avg_ratio: number | null;
  avg_duration_s: number | null;
  monthly_series: { month: string; extractions: number; grams: number; avg_rating: number | null }[];
  rating_trend: { date: string; rating: number; coffee: string; ratio: number | null; duration_s: number | null }[];
  top_coffees: { name: string; avg_rating: number; sample_size: number }[];
  top_roasters: { name: string; count: number }[];
  top_origins: { name: string; count: number }[];
  aroma_distribution: { category: string; count: number }[];
  method_distribution: { method: string; count: number }[];
}

export interface BudgetDashboard {
  currency: string;
  excluded_currencies: string[];
  period: string;
  start_date: string | null;
  end_date: string | null;
  include_amortization: boolean;
  kpis: {
    month_spend: number;
    year_spend: number;
    total_spend: number;
    period_spend: number;
    avg_cup_cost: number | null;
    avg_direct_cup_cost: number | null;
    avg_full_cup_cost: number | null;
    cups_prepared: number;
    total_cups_all_time: number;
    grams_consumed: number;
    monthly_budget: number | null;
    monthly_remaining: number | null;
    annual_budget: number | null;
    annual_remaining: number | null;
    projected_month_end_spend: number;
  };
  cafe_comparison: {
    comparable_cups_period: number;
    cafe_equivalent_period: number;
    savings_direct_period: number;
    savings_full_period: number;
    all_time_savings: number;
    cafe_prices: Record<string, number>;
    assumptions: string[];
  };
}

export interface AcademyOverview {
  total_lessons: number;
  completed_lessons: number;
  completion_pct: number;
  rank: { rank: number; total_xp: number; title: string; progress_pct: number };
  weekly_goal: { target_lessons: number | null; completed_this_week: number; note: string };
  next_recommended_lesson: { slug: string; title: string; level: number; reason: string } | null;
  lessons: { slug: string; title: string; level: number; completed: boolean; duration_min: number }[];
  due_reviews: { slug: string; title: string; weak_concepts: string[] }[];
}

export interface AcademyReply {
  mode: string;
  used_ai: boolean;
  provider: string | null;
  equipment_referenced: string[];
  reply: string;
}

export interface PassportOverview {
  discovered_count: number;
  total_countries: number;
  global_progress_pct: number;
  latest_discovery: { code: string; country_name: string; flag: string; discovered_at: string } | null;
  unlocked_achievements_count: number;
  stamps: { code: string; country_name: string; first_tasted_at: string; extraction_count: number; flag: string }[];
}

export interface PassportRecommendations {
  discovered_count: number;
  based_on_rated_extractions: number;
  ai_used: boolean;
  ai_provider: string | null;
  disclaimer: string;
  recommendations: { code: string; country_name: string; flag: string; why: string; source: string }[];
}

interface PreferenceScore {
  label: string;
  avg_rating: number;
  sample_size: number;
}

export interface TasteProfile {
  sample_size: number;
  sufficient_data: boolean;
  declared_aroma_preferences: string[];
  declared_roast_preferences: string[];
  radar: { axis: string; score: number; has_data: boolean; sample_size: number }[];
  preferred_origins: PreferenceScore[];
  preferred_processes: PreferenceScore[];
  preferred_roasts: PreferenceScore[];
  preferred_varietals: PreferenceScore[];
  preferred_aromas: { category: string; weight: number }[];
  sweet_spot_ratio: number | null;
  sweet_spot_ratio_n: number;
  least_liked: { coffee: string; rating: number; date: string }[];
}

export interface AnnualWrapped {
  year: number;
  has_data: boolean;
  total_extractions: number;
  active_brew_days?: number;
  total_grams_brewed?: number;
  unique_coffees?: number;
  top_coffee?: string | null;
  top_origin?: string | null;
  top_roaster?: string | null;
  top_aroma?: string | null;
  busiest_month?: string | null;
  highest_rated_shot?: {
    coffee: string;
    rating: number;
    dose_g: number | null;
    yield_g: number | null;
    duration_s: number | null;
  } | null;
}

export interface AcademyGrade {
  score: number;
  total: number;
  score_pct: number;
  passed: boolean;
  xp_earned: number;
  total_xp: number;
  feedback: {
    question_index: number;
    question_type: string;
    correct: boolean;
    correct_index: number;
    explanation: string;
  }[];
}

export interface AcademyQuizResult extends AcademyGrade {
  slug: string;
  completed: boolean;
  next_review_at: string | null;
  weak_concepts: string[];
}

export interface AcademyExam {
  level: number;
  title: string;
  pass_threshold_pct: number;
  xp_reward: number;
  questions: { type: string; concept: string | null; question: string; options: string[] }[];
}

export interface AcademyExamResult extends AcademyGrade {
  level: number;
  pass_threshold_pct: number;
  certificate_code: string | null;
  certificate_title: string | null;
  certificate_disclaimer: string;
}

export interface AcademyExercise {
  id: string;
  exercise_id: string;
  lesson_slug: string;
  status: string;
  target_extractions: number;
  started_at: string;
}

export interface AcademyExerciseResult {
  session_id: string;
  exercise_id: string;
  status: string;
  xp_earned: number;
  total_xp: number;
  analysis: { count: number; summary: string; highlights: string[]; avg_rating?: number | null };
}

export interface AcademySettings {
  weekly_goal_lessons: number | null;
  total_xp: number;
}

export interface PassportCountry {
  code: string;
  name: string;
  flag: string;
  continent: string;
  continent_label: string;
  lat: number;
  lon: number;
  stamp_motif: string;
  culture: string;
  history: string;
  regions: string[];
  varietals: string[];
  altitude: string;
  processes: string[];
  aromatic_tendencies: string;
  terroir: string;
  harvest: string;
  sources: string[];
  tasted: boolean;
  extraction_count: number;
  avg_rating: number | null;
  first_tasted_at: string | null;
  tasted_coffees: {
    id: string;
    name: string;
    roaster: string | null;
    region: string | null;
    varietal: string | null;
    process: string | null;
    extractions: number;
    avg_rating: number | null;
  }[];
}

export interface Discovery {
  mode: "match" | "explore";
  based_on_rated_extractions: number;
  disclaimer: string;
  recommendations: {
    id: string;
    recommendation_kind: "generic_origin_profile";
    title: string;
    origin_country: string;
    region: string;
    varietal: string;
    process: string;
    roast_level: string;
    aroma_families: string[];
    typical_notes: string[];
    why: string;
  }[];
}
