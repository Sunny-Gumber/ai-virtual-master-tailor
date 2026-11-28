import type {
  AuditLogEntry,
  AuthTokenResponse,
  Customer,
  CustomFieldDefinition,
  MeasurementFieldSpec,
  MeasurementHistoryEntry,
  MeasurementRecord,
  UnitCode,
  UserProfile,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "/api/v1";

const ACCESS_KEY = "mt_access_token";
const REFRESH_KEY = "mt_refresh_token";

export class ApiError extends Error {
  status: number;
  detail: unknown;

  constructor(message: string, status: number, detail?: unknown) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

export function getStoredTokens(): { accessToken: string | null; refreshToken: string | null } {
  if (typeof window === "undefined") return { accessToken: null, refreshToken: null };
  return {
    accessToken: window.localStorage.getItem(ACCESS_KEY),
    refreshToken: window.localStorage.getItem(REFRESH_KEY),
  };
}

export function storeTokens(access: string, refresh: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(ACCESS_KEY, access);
  window.localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(ACCESS_KEY);
  window.localStorage.removeItem(REFRESH_KEY);
}

async function parseErrorMessage(resp: Response): Promise<{ msg: string; detail: unknown }> {
  try {
    const body = await resp.json();
    const detail = body.detail;
    if (typeof detail === "string") return { msg: detail, detail };
    if (detail && typeof detail === "object" && "message" in detail) {
      const errs = Array.isArray((detail as { errors?: unknown[] }).errors)
        ? ((detail as { errors: { message: string }[] }).errors).map((e) => e.message).join(" ")
        : "";
      return {
        msg: `${(detail as { message: string }).message}${errs ? ` ${errs}` : ""}`,
        detail,
      };
    }
    if (Array.isArray(detail)) {
      return {
        msg: detail.map((d: { msg?: string }) => d.msg || "Invalid input").join(" "),
        detail,
      };
    }
    return { msg: `Request failed (${resp.status})`, detail: body };
  } catch {
    return { msg: `Request failed (${resp.status})`, detail: null };
  }
}

async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  { auth = true, retryRefresh = true }: { auth?: boolean; retryRefresh?: boolean } = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && !(options.body instanceof FormData) && typeof options.body === "string") {
    headers.set("Content-Type", "application/json");
  }
  if (auth) {
    const { accessToken } = getStoredTokens();
    if (accessToken) {
      headers.set("Authorization", `Bearer ${accessToken}`);
    }
  }

  const resp = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (resp.status === 401 && auth && retryRefresh) {
    const { refreshToken } = getStoredTokens();
    if (refreshToken) {
      const refResp = await fetch(`${API_BASE}/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refreshToken }),
      });
      if (refResp.ok) {
        const refreshed = (await refResp.json()) as AuthTokenResponse;
        storeTokens(refreshed.access_token, refreshed.refresh_token);
        return apiFetch<T>(path, options, { auth: true, retryRefresh: false });
      }
      clearTokens();
    }
  }

  if (!resp.ok) {
    const { msg, detail } = await parseErrorMessage(resp);
    throw new ApiError(msg, resp.status, detail);
  }

  if (resp.status === 204) {
    return undefined as T;
  }

  return (await resp.json()) as T;
}

export const api = {
  // Auth
  register(payload: {
    email: string;
    password: string;
    full_name: string;
    role: "tailor" | "boutique_staff" | "learner";
    skill_level: string;
    preferred_unit: UnitCode;
    preferred_language: "en" | "hi" | "hinglish";
    business_name?: string;
  }) {
    return apiFetch<AuthTokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }, { auth: false });
  },

  login(email: string, password: string) {
    return apiFetch<AuthTokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }, { auth: false });
  },

  me() {
    return apiFetch<UserProfile>("/auth/me");
  },

  updateMe(payload: Partial<Pick<UserProfile, "full_name" | "skill_level" | "preferred_unit" | "preferred_language" | "business_name">>) {
    return apiFetch<UserProfile>("/auth/me", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  // Customers
  listCustomers(search?: string, includeArchived = false) {
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (includeArchived) params.set("include_archived", "true");
    const qs = params.toString();
    return apiFetch<Customer[]>(`/customers${qs ? `?${qs}` : ""}`);
  },

  getCustomer(customerId: string) {
    return apiFetch<Customer>(`/customers/${customerId}`);
  },

  createCustomer(payload: {
    full_name: string;
    phone?: string | null;
    email?: string | null;
    gender_preference: string;
    age_group: string;
    fitting_preference: string;
    fitting_notes?: string | null;
  }) {
    return apiFetch<Customer>("/customers", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateCustomer(customerId: string, payload: Record<string, unknown>) {
    return apiFetch<Customer>(`/customers/${customerId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  deleteCustomer(customerId: string) {
    return apiFetch<void>(`/customers/${customerId}`, {
      method: "DELETE",
    });
  },

  // Measurements
  getMeasurementCatalog() {
    return apiFetch<{ fields: MeasurementFieldSpec[] }>("/measurements/catalog", {}, { auth: false });
  },

  listMeasurements(customerId: string, unit?: UnitCode) {
    const qs = unit ? `?unit=${unit}` : "";
    return apiFetch<MeasurementRecord[]>(`/customers/${customerId}/measurements${qs}`);
  },

  createMeasurement(customerId: string, payload: Record<string, unknown>) {
    return apiFetch<MeasurementRecord>(`/customers/${customerId}/measurements`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateMeasurement(customerId: string, recordId: string, payload: Record<string, unknown>) {
    return apiFetch<MeasurementRecord>(`/customers/${customerId}/measurements/${recordId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  getMeasurementHistory(customerId: string, recordId: string) {
    return apiFetch<MeasurementHistoryEntry[]>(
      `/customers/${customerId}/measurements/${recordId}/history`,
    );
  },

  async exportVit(customerId: string, recordId: string, unit: UnitCode): Promise<string> {
    const { accessToken } = getStoredTokens();
    const resp = await fetch(
      `${API_BASE}/customers/${customerId}/measurements/${recordId}/export.vit?unit=${unit}`,
      { headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {} },
    );
    if (!resp.ok) throw new ApiError("Could not export Seamly2D .vit file.", resp.status);
    return resp.text();
  },

  async importVit(customerId: string, xmlText: string, label: string): Promise<MeasurementRecord> {
    return apiFetch<MeasurementRecord>(
      `/customers/${customerId}/measurements/import-vit?record_label=${encodeURIComponent(label)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/xml" },
        body: xmlText,
      },
    );
  },

  // Custom fields
  listCustomFields() {
    return apiFetch<CustomFieldDefinition[]>("/custom-fields");
  },

  createCustomField(payload: {
    label: string;
    category: string;
    guidance?: string | null;
    default_unit: UnitCode;
  }) {
    return apiFetch<CustomFieldDefinition>("/custom-fields", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  deleteCustomField(fieldId: string) {
    return apiFetch<void>(`/custom-fields/${fieldId}`, { method: "DELETE" });
  },

  // Audit logs
  listMyAuditLogs(limit = 50) {
    return apiFetch<AuditLogEntry[]>(`/audit-logs/me?limit=${limit}`);
  },

  // Cut & Stitch Studio
  getStudioGarments() {
    return apiFetch<{
      garments: import("./types").GarmentCatalogItem[];
      fabric_types: import("./types").FabricTypeOption[];
      standard_fabric_widths_in: number[];
    }>("/studio/garments", {}, { auth: false });
  },

  generateStudioPackage(payload: Record<string, unknown>) {
    return apiFetch<import("./types").StudioGenerateResponse>("/studio/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async downloadStudioPdf(payload: Record<string, unknown>, filename: string): Promise<void> {
    const { accessToken } = getStoredTokens();
    const resp = await fetch(`${API_BASE}/studio/export-pdf`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      },
      body: JSON.stringify(payload),
    });
    if (!resp.ok) {
      const { msg, detail } = await parseErrorMessage(resp);
      throw new ApiError(msg, resp.status, detail);
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  },

  listStudioRuns(limit = 25) {
    return apiFetch<import("./types").PatternRunSummary[]>(`/studio/runs?limit=${limit}`);
  },

  // 14-Lesson Learning Academy
  listAcademyLessons() {
    return apiFetch<{
      total_lessons: number;
      completed_lessons: number;
      completion_pct: number;
      lessons: import("./types").AcademyLessonSummary[];
    }>("/learn/lessons");
  },

  getAcademyLesson(lessonNumber: number) {
    return apiFetch<import("./types").AcademyLessonDetail>(`/learn/lessons/${lessonNumber}`);
  },

  updateLessonProgress(
    lessonNumber: number,
    payload: { status: "not_started" | "in_progress" | "completed"; completed_drills: number[]; notes?: string | null }
  ) {
    return apiFetch<{ lesson_number: number; progress: import("./types").LessonProgressState }>(
      `/learn/lessons/${lessonNumber}/progress`,
      { method: "PUT", body: JSON.stringify(payload) }
    );
  },

  submitLessonQuiz(lessonNumber: number, answers: Record<string, number>) {
    return apiFetch<import("./types").LessonQuizGradeResponse>(`/learn/lessons/${lessonNumber}/quiz`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },

  // Optional AI Master Tailor
  getAISettings() {
    return apiFetch<import("./types").AISettings>("/assistant/settings");
  },

  updateAISettings(payload: {
    provider: "offline" | "ollama" | "openai_compatible";
    base_url?: string | null;
    model_name?: string | null;
    api_key?: string | null;
    clear_api_key?: boolean;
  }) {
    return apiFetch<import("./types").AISettings>("/assistant/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  getAssistantHistory() {
    return apiFetch<import("./types").AssistantChatMessage[]>("/assistant/history");
  },

  clearAssistantHistory() {
    return apiFetch<void>("/assistant/history", { method: "DELETE" });
  },

  askMasterTailor(payload: { question: string; pattern_run_id?: string | null }) {
    return apiFetch<import("./types").AssistantAskResponse>("/assistant/ask", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};
