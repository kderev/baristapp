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
