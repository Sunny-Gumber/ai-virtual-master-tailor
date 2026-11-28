/**
 * Shared TypeScript types for Phase 2: Auth, Customers, Separated Measurements,
 * History Diffs, Custom Fields, and Audit Logs.
 */

export type UnitCode = "in" | "cm";
export type MeasurementCategory = "body" | "garment" | "wearing_ease" | "design_ease";
export type DiagramView = "front" | "back" | "side";
export type UserRole = "admin" | "tailor" | "boutique_staff" | "learner";
export type SkillLevel =
  | "complete_beginner"
  | "basic_cutting"
  | "basic_stitching"
  | "experienced_tailor";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  skill_level: SkillLevel;
  preferred_unit: UnitCode;
  preferred_language: "en" | "hi" | "hinglish";
  business_name: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: UserProfile;
}

export interface Customer {
  id: string;
  owner_user_id: string;
  full_name: string;
  phone: string | null;
  email: string | null;
  gender_preference: "indian_womens" | "western_womens" | "mens" | "children" | "unisex";
  age_group: "infant" | "child" | "teen" | "adult" | "senior";
  fitting_preference: "snug" | "fitted" | "regular" | "comfort" | "loose";
  fitting_notes: string | null;
  extension_metadata: Record<string, unknown>;
  is_archived: boolean;
  measurement_count: number;
  latest_measurement_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface MeasurementFieldSpec {
  key: string;
  label: string;
  hindi_hint: string;
  category: MeasurementCategory;
  diagram_view: DiagramView;
  pin_id: string;
  min_mm: number;
  max_mm: number;
  tape_placement: string;
  snugness: string;
  common_mistake: string;
  seamly_name: string | null;
}

export interface CustomMeasurementItem {
  field_key: string;
  label: string;
  category: MeasurementCategory;
  value: number;
  value_mm?: number;
  unit_entered?: UnitCode;
  unit?: UnitCode;
  notes: string | null;
}

export interface MeasurementWarning {
  code: string;
  severity: "warning" | "info";
  field: string;
  related_fields: string[];
  message: string;
  guidance: string;
}

export interface MeasurementRecord {
  id: string;
  customer_id: string;
  owner_user_id: string;
  record_label: string;
  garment_context: string | null;
  unit_entered: UnitCode;
  display_unit: UnitCode;
  weight_kg: number | null;
  body_measurements: Record<string, number>;
  garment_measurements: Record<string, number>;
  wearing_ease: Record<string, number>;
  design_ease: Record<string, number>;
  body_measurements_mm: Record<string, number>;
  garment_measurements_mm: Record<string, number>;
  wearing_ease_mm: Record<string, number>;
  design_ease_mm: Record<string, number>;
  custom_measurements: CustomMeasurementItem[];
  validation_warnings: MeasurementWarning[];
  fitting_notes: string | null;
  is_current: boolean;
  current_version: number;
  schema_version: string;
  extension_metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface MeasurementHistoryDiff {
  category: string;
  field: string;
  label?: string;
  old_value?: unknown;
  new_value?: unknown;
  old_value_mm?: number | null;
  new_value_mm?: number | null;
}

export interface MeasurementHistoryEntry {
  id: string;
  customer_id: string;
  measurement_record_id: string;
  version_number: number;
  change_type: string;
  change_reason: string | null;
  changed_by_user_id: string | null;
  snapshot_json: Record<string, unknown>;
  diff_json: MeasurementHistoryDiff[];
  recorded_at: string;
}

export interface CustomFieldDefinition {
  id: string;
  owner_user_id: string;
  field_key: string;
  label: string;
  category: MeasurementCategory;
  guidance: string | null;
  default_unit: UnitCode;
  is_active: boolean;
  created_at: string;
}

export interface AuditLogEntry {
  id: string;
  user_id: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  ip_address: string | null;
  metadata_json: Record<string, unknown>;
  created_at: string;
}

export interface GarmentCatalogItem {
  code: string;
  name: string;
  hindi_name: string;
  category: string;
  difficulty: string;
  description: string;
  method_reference: string;
  required_measurements: string[];
  optional_measurements: string[];
  supported_options: string[];
  estimated_time_minutes: number;
}

export interface FabricTypeOption {
  code: string;
  label: string;
  shrinkage_pct: number;
  recommended_needle: string;
  beginner_tip: string;
}

export interface GeneratedPatternPiece {
  piece_code: string;
  name: string;
  fabric_role: string;
  cut_quantity: number;
  cut_on_fold: boolean;
  mirror_pair: boolean;
  cut_instruction: string;
  width_display: string;
  height_display: string;
  width_mm: number;
  height_mm: number;
  notes: string;
  svg: string;
}

export interface StudioGenerateResponse {
  run_id: string | null;
  customer_name: string;
  garment_code: string;
  garment_name: string;
  formula_version: string;
  method_reference: string;
  verification_status: string;
  unit: UnitCode;
  qc_report: {
    passed: boolean;
    checks: { code: string; status: "pass" | "warning" | "error"; message: string; measured_delta_mm?: number | null }[];
  };
  pieces: GeneratedPatternPiece[];
  formula_audit: {
    parameter: string;
    formula: string;
    value_display: string;
    value_num: number;
    explanation: string;
  }[];
  chalk_steps: {
    step_number: number;
    piece_name: string;
    action: string;
    measurement_display: string | null;
    detail: string;
  }[];
  fabric: {
    fabric_width_inches: number;
    fabric_width_mm: number;
    fabric_type: string;
    fabric_type_label: string;
    recommended_needle: string;
    beginner_fabric_tip: string;
    fold_mode: string;
    usable_layout_width_mm: number;
    main_net_metres: number;
    extra_allowance_metres: number;
    total_main_metres: number;
    lining_metres: number;
    interfacing_metres: number;
    cutting_wastage_pct: number;
    cloth_sufficiency: {
      available_metres: number;
      required_metres: number;
      is_sufficient: boolean;
      delta_metres: number;
      message: string;
    } | null;
    assumptions: string[];
    warnings: string[];
    layout_svg: string;
  };
  execution_guide: {
    total_estimated_minutes: number;
    steps: {
      step_number: number;
      stage: string;
      title: string;
      instructions: string;
      tools: string[];
      estimated_minutes: number;
      common_mistake: string;
      checkpoint: string;
      diagram_svg: string;
    }[];
    final_quality_checklist: string[];
  };
}
