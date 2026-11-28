"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  History,
  Info,
  Plus,
  Ruler,
  Save,
  Trash2,
  Upload,
  X,
} from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type {
  Customer,
  CustomFieldDefinition,
  CustomMeasurementItem,
  DiagramView,
  MeasurementCategory,
  MeasurementFieldSpec,
  MeasurementHistoryEntry,
  MeasurementRecord,
  MeasurementWarning,
  UnitCode,
} from "@/lib/types";
import { convertRecordStrings, convertValue, formatMm } from "@/lib/units";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";
import { MeasurementDiagram } from "@/components/MeasurementDiagram";

type StudioTab = MeasurementCategory | "custom";

const TAB_META: Record<
  StudioTab,
  { step: string; short: string; title: string; subtitle: string; badge: string }
> = {
  body: {
    step: "1",
    short: "Body",
    title: "Raw Body Measurements",
    subtitle:
      "Measure snugly directly on the body over light clothing. Never add loosening or extra fabric here — your raw numbers are never altered.",
    badge: "Raw Body",
  },
  garment: {
    step: "2",
    short: "Garment",
    title: "Garment Lengths & Neck Depths",
    subtitle:
      "Enter how long or deep the customer wants the finished kurti, blouse, sleeve, neckline, or salwar.",
    badge: "Finished Length",
  },
  wearing_ease: {
    step: "3",
    short: "Wearing Ease",
    title: "Wearing Ease (Comfort Loosening)",
    subtitle:
      "Extra room added for breathing, sitting, and moving comfortably (e.g., 2–3 in on bust for cotton kurtis, 0.5–1 in for fitted blouses).",
    badge: "Comfort Ease",
  },
  design_ease: {
    step: "4",
    short: "Design Ease",
    title: "Design Ease (Style Fullness)",
    subtitle:
      "Additional fullness for style silhouettes such as A-line flare, Patiala pleats, Pakistani relaxed cut, or gathered sleeves.",
    badge: "Style Fullness",
  },
  custom: {
    step: "5",
    short: "Custom & Notes",
    title: "Custom Measurements & Fitting Notes",
    subtitle:
      "Add tailor-specific measurements (categorized cleanly) and individual posture or fitting preferences.",
    badge: "Custom + Notes",
  },
};

function numbersToStrings(map: Record<string, number> | undefined): Record<string, string> {
  const out: Record<string, string> = {};
  if (!map) return out;
  for (const [k, v] of Object.entries(map)) {
    out[k] = String(v);
  }
  return out;
}

function stringsToNumbers(map: Record<string, string>): Record<string, number> {
  const out: Record<string, number> = {};
  for (const [k, raw] of Object.entries(map)) {
    const trimmed = raw.trim();
    if (!trimmed) continue;
    const parsed = Number(trimmed);
    if (Number.isFinite(parsed)) {
      out[k] = parsed;
    }
  }
  return out;
}

export default function CustomerMeasurementStudioPage() {
  const params = useParams<{ id: string }>();
  const customerId = params.id;
  const { user } = useAuth();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [customer, setCustomer] = useState<Customer | null>(null);
  const [catalog, setCatalog] = useState<MeasurementFieldSpec[]>([]);
  const [customFieldDefs, setCustomFieldDefs] = useState<CustomFieldDefinition[]>([]);
  const [records, setRecords] = useState<MeasurementRecord[]>([]);
  const [selectedRecordId, setSelectedRecordId] = useState<string | "new">("new");
  const [loading, setLoading] = useState(true);

  // Active display & entry unit
  const [unit, setUnit] = useState<UnitCode>("in");
  const [activeTab, setActiveTab] = useState<StudioTab>("body");
  const [diagramView, setDiagramView] = useState<DiagramView>("front");
  const [activeFieldKey, setActiveFieldKey] = useState<string>("bust");
  const [mobileDiagramOpen, setMobileDiagramOpen] = useState(false);

  // Form state (separated strictly into 4 buckets + custom + metadata)
  const [recordLabel, setRecordLabel] = useState("Standard Measurements");
  const [garmentContext, setGarmentContext] = useState("");
  const [weightKg, setWeightKg] = useState("");
  const [bodyVals, setBodyVals] = useState<Record<string, string>>({});
  const [garmentVals, setGarmentVals] = useState<Record<string, string>>({});
  const [wearingEaseVals, setWearingEaseVals] = useState<Record<string, string>>({});
  const [designEaseVals, setDesignEaseVals] = useState<Record<string, string>>({});
  const [customItems, setCustomItems] = useState<
    { field_key: string; label: string; category: MeasurementCategory; value: string; notes: string }[]
  >([]);
  const [fittingNotes, setFittingNotes] = useState("");
  const [changeReason, setChangeReason] = useState("");
  const [warnings, setWarnings] = useState<MeasurementWarning[]>([]);

  // Quick ad-hoc custom row inputs
  const [newCustomLabel, setNewCustomLabel] = useState("");
  const [newCustomCategory, setNewCustomCategory] = useState<MeasurementCategory>("body");
  const [newCustomValue, setNewCustomValue] = useState("");

  // Save & History UI states
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [historyEntries, setHistoryEntries] = useState<MeasurementHistoryEntry[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const catalogByKey = useMemo(() => {
    const map: Record<string, MeasurementFieldSpec> = {};
    for (const f of catalog) map[f.key] = f;
    return map;
  }, [catalog]);

  const activeFieldSpec = catalogByKey[activeFieldKey] || catalog[0] || null;

  const hydrateFromRecord = useCallback((rec: MeasurementRecord) => {
    setSelectedRecordId(rec.id);
    setUnit(rec.display_unit);
    setRecordLabel(rec.record_label);
    setGarmentContext(rec.garment_context || "");
    setWeightKg(rec.weight_kg !== null ? String(rec.weight_kg) : "");
    setBodyVals(numbersToStrings(rec.body_measurements));
    setGarmentVals(numbersToStrings(rec.garment_measurements));
    setWearingEaseVals(numbersToStrings(rec.wearing_ease));
    setDesignEaseVals(numbersToStrings(rec.design_ease));
    setCustomItems(
      (rec.custom_measurements || []).map((c: CustomMeasurementItem) => ({
        field_key: c.field_key,
        label: c.label,
        category: c.category,
        value: String(c.value),
        notes: c.notes || "",
      })),
    );
    setFittingNotes(rec.fitting_notes || "");
    setWarnings(rec.validation_warnings || []);
    setChangeReason("");
  }, []);

  const startNewRecord = useCallback(
    (preferredUnit: UnitCode) => {
      setSelectedRecordId("new");
      setUnit(preferredUnit);
      setRecordLabel(`Measurements Set #${records.length + 1}`);
      setGarmentContext("");
      setWeightKg("");
      setBodyVals({});
      setGarmentVals({});
      setWearingEaseVals({});
      setDesignEaseVals({});
      setCustomItems([]);
      setFittingNotes("");
      setWarnings([]);
      setChangeReason("Initial measurement entry");
      setSaveMessage(null);
      setError(null);
    },
    [records.length],
  );

  const loadAll = useCallback(async () => {
    if (!user || !customerId) return;
    setLoading(true);
    setError(null);
    try {
      const [cust, catResp, defs, measList] = await Promise.all([
        api.getCustomer(customerId),
        api.getMeasurementCatalog(),
        api.listCustomFields(),
        api.listMeasurements(customerId, user.preferred_unit),
      ]);
      setCustomer(cust);
      setCatalog(catResp.fields);
      setCustomFieldDefs(defs);
      setRecords(measList);
      if (measList.length > 0) {
        hydrateFromRecord(measList[0]);
      } else {
        setUnit(user.preferred_unit);
        setSelectedRecordId("new");
        setRecordLabel("Standard Measurements");
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load measurement studio.");
    } finally {
      setLoading(false);
    }
  }, [user, customerId, hydrateFromRecord]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  function handleUnitToggle(nextUnit: UnitCode) {
    if (nextUnit === unit) return;
    setBodyVals((prev) => convertRecordStrings(prev, unit, nextUnit));
    setGarmentVals((prev) => convertRecordStrings(prev, unit, nextUnit));
    setWearingEaseVals((prev) => convertRecordStrings(prev, unit, nextUnit));
    setDesignEaseVals((prev) => convertRecordStrings(prev, unit, nextUnit));
    setCustomItems((prev) =>
      prev.map((c) => {
        const parsed = Number(c.value);
        return {
          ...c,
          value: c.value.trim() && Number.isFinite(parsed) ? String(convertValue(parsed, unit, nextUnit)) : c.value,
        };
      }),
    );
    setUnit(nextUnit);
  }

  function handleFocusField(fieldKey: string) {
    setActiveFieldKey(fieldKey);
    const spec = catalogByKey[fieldKey];
    if (spec) {
      setDiagramView(spec.diagram_view);
    }
  }

  function handleSelectPinFromDiagram(fieldKey: string) {
    setActiveFieldKey(fieldKey);
    const spec = catalogByKey[fieldKey];
    if (spec) {
      setActiveTab(spec.category);
    }
  }

  async function handleSelectExistingRecord(recordId: string) {
    if (recordId === "new") {
      startNewRecord(unit);
      return;
    }
    const found = records.find((r) => r.id === recordId);
    if (found) {
      try {
        const fresh = await api.listMeasurements(customerId, unit);
        setRecords(fresh);
        const match = fresh.find((r) => r.id === recordId) || found;
        hydrateFromRecord(match);
        setSaveMessage(null);
        setError(null);
      } catch {
        hydrateFromRecord(found);
      }
    }
  }

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSaveMessage(null);
    setError(null);

    const parsedWeight = weightKg.trim() ? Number(weightKg.trim()) : null;
    const customPayload = customItems
      .filter((c) => c.label.trim() && c.value.trim() && Number.isFinite(Number(c.value)))
      .map((c) => ({
        field_key: c.field_key,
        label: c.label.trim(),
        category: c.category,
        value: Number(c.value),
        unit,
        notes: c.notes.trim() || null,
      }));

    const payload = {
      record_label: recordLabel.trim() || "Standard Measurements",
      garment_context: garmentContext.trim() || null,
      unit,
      weight_kg: parsedWeight !== null && Number.isFinite(parsedWeight) ? parsedWeight : null,
      body_measurements: stringsToNumbers(bodyVals),
      garment_measurements: stringsToNumbers(garmentVals),
      wearing_ease: stringsToNumbers(wearingEaseVals),
      design_ease: stringsToNumbers(designEaseVals),
      custom_measurements: customPayload,
      fitting_notes: fittingNotes.trim() || null,
      change_reason: changeReason.trim() || (selectedRecordId === "new" ? "Initial entry" : "Measurement updated"),
    };

    try {
      const saved =
        selectedRecordId === "new"
          ? await api.createMeasurement(customerId, payload)
          : await api.updateMeasurement(customerId, selectedRecordId, payload);

      const refreshed = await api.listMeasurements(customerId, unit);
      setRecords(refreshed);
      hydrateFromRecord(saved);
      setSaveMessage(
        saved.validation_warnings.length > 0
          ? `Saved v${saved.current_version} exactly as entered (${saved.validation_warnings.length} advisory warning${saved.validation_warnings.length > 1 ? "s" : ""} below).`
          : `Saved v${saved.current_version} cleanly in PostgreSQL with full history snapshot.`,
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save measurements.");
    } finally {
      setSaving(false);
    }
  }

  async function openHistoryDrawer() {
    if (selectedRecordId === "new") return;
    setHistoryOpen(true);
    setHistoryLoading(true);
    try {
      setHistoryEntries(await api.getMeasurementHistory(customerId, selectedRecordId));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load measurement history.");
    } finally {
      setHistoryLoading(false);
    }
  }

  async function handleExportVit() {
    if (selectedRecordId === "new" || !customer) return;
    try {
      const xml = await api.exportVit(customerId, selectedRecordId, unit);
      const blob = new Blob([xml], { type: "application/xml" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${customer.full_name.replace(/\s+/g, "_")}_measurements.vit`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to export .vit file.");
    }
  }

  async function handleImportVitFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const imported = await api.importVit(customerId, text, `Imported: ${file.name}`);
      const refreshed = await api.listMeasurements(customerId, imported.display_unit);
      setRecords(refreshed);
      hydrateFromRecord(imported);
      setSaveMessage(`Imported "${file.name}" as a new measurement record.`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid Seamly2D .vit/.smis XML file.");
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  function addAdHocCustomField() {
    if (!newCustomLabel.trim() || !newCustomValue.trim()) return;
    const key = newCustomLabel
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_|_$/g, "");
    if (!key) return;
    setCustomItems((prev) => [
      ...prev,
      {
        field_key: key,
        label: newCustomLabel.trim(),
        category: newCustomCategory,
        value: newCustomValue.trim(),
        notes: "",
      },
    ]);
    setNewCustomLabel("");
    setNewCustomValue("");
  }

  function addPresetCustomField(def: CustomFieldDefinition) {
    if (customItems.some((c) => c.field_key === def.field_key)) return;
    setCustomItems((prev) => [
      ...prev,
      {
        field_key: def.field_key,
        label: def.label,
        category: def.category,
        value: "",
        notes: def.guidance || "",
      },
    ]);
  }

  // Informational live sum preview (Body + Wearing Ease + Design Ease = Total Finished)
  const easeSummaryRows = useMemo(() => {
    const pairs = [
      { label: "Bust", body: "bust", wearing: "bust_wearing_ease", design: "bust_design_ease" },
      { label: "Waist", body: "waist", wearing: "waist_wearing_ease", design: "waist_design_ease" },
      { label: "Hip", body: "hip", wearing: "hip_wearing_ease", design: "hip_design_ease" },
    ];
    return pairs.map((p) => {
      const b = Number(bodyVals[p.body] || 0);
      const w = Number(wearingEaseVals[p.wearing] || 0);
      const d = Number(designEaseVals[p.design] || 0);
      const hasBody = Boolean(bodyVals[p.body]?.trim() && Number.isFinite(b));
      return {
        label: p.label,
        hasBody,
        body: b,
        wearing: Number.isFinite(w) ? w : 0,
        design: Number.isFinite(d) ? d : 0,
        total: Math.round((b + (Number.isFinite(w) ? w : 0) + (Number.isFinite(d) ? d : 0)) * 100) / 100,
      };
    });
  }, [bodyVals, wearingEaseVals, designEaseVals]);

  const currentTabFields = useMemo(() => {
    if (activeTab === "custom") return [];
    return catalog.filter((f) => f.category === activeTab);
  }, [catalog, activeTab]);

  function getBucketState(category: MeasurementCategory): [Record<string, string>, React.Dispatch<React.SetStateAction<Record<string, string>>>] {
    if (category === "body") return [bodyVals, setBodyVals];
    if (category === "garment") return [garmentVals, setGarmentVals];
    if (category === "wearing_ease") return [wearingEaseVals, setWearingEaseVals];
    return [designEaseVals, setDesignEaseVals];
  }

  return (
    <AppShell>
      {loading ? (
        <div className="atelier-card p-8 text-center text-sm text-[#665D54]">
          Loading customer measurement studio…
        </div>
      ) : !customer ? (
        <div className="atelier-card space-y-4 p-8 text-center">
          <p className="text-sm font-semibold text-red-700">{error || "Customer not found."}</p>
          <Link href="/customers" className="atelier-btn-secondary">
            Back to Customers
          </Link>
        </div>
      ) : (
        <div className="space-y-5">
          {/* Studio Top Header */}
          <div className="atelier-card p-4 sm:p-5">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
              <div className="space-y-1">
                <Link
                  href="/customers"
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-sindoor-600 hover:underline"
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  Back to Customer Diary
                </Link>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h1 className="font-serif text-2xl font-bold text-indigoTailor-900">
                    {customer.full_name}
                  </h1>
                  <span className="rounded-full bg-linen-200 px-2.5 py-0.5 text-xs font-semibold capitalize text-indigoTailor-800">
                    {customer.fitting_preference} fit
                  </span>
                </div>
                {customer.fitting_notes && (
                  <p className="text-xs text-[#665D54]">{customer.fitting_notes}</p>
                )}
              </div>

              {/* Unit Toggle + Record Controls */}
              <div className="flex flex-wrap items-center gap-2.5">
                <div
                  className="inline-flex rounded-xl border border-linen-300 bg-linen-100 p-1"
                  role="group"
                  aria-label="Measurement Unit Switcher"
                >
                  <button
                    type="button"
                    id="unit-btn-in"
                    onClick={() => handleUnitToggle("in")}
                    className={`min-h-[38px] rounded-lg px-3.5 text-xs font-bold transition-colors ${
                      unit === "in"
                        ? "bg-indigoTailor-800 text-white shadow-sm"
                        : "text-[#665D54] hover:text-indigoTailor-900"
                    }`}
                  >
                    Inches (in)
                  </button>
                  <button
                    type="button"
                    id="unit-btn-cm"
                    onClick={() => handleUnitToggle("cm")}
                    className={`min-h-[38px] rounded-lg px-3.5 text-xs font-bold transition-colors ${
                      unit === "cm"
                        ? "bg-indigoTailor-800 text-white shadow-sm"
                        : "text-[#665D54] hover:text-indigoTailor-900"
                    }`}
                  >
                    Centimetres (cm)
                  </button>
                </div>

                {selectedRecordId !== "new" && (
                  <>
                    <button
                      type="button"
                      id="btn-view-history"
                      onClick={openHistoryDrawer}
                      className="atelier-btn-secondary min-h-[40px] px-3 text-xs"
                    >
                      <History className="h-4 w-4" />
                      History
                    </button>
                    <button
                      type="button"
                      onClick={handleExportVit}
                      title="Export Seamly2D / OpenSloper .vit XML"
                      className="atelier-btn-secondary min-h-[40px] px-3 text-xs"
                    >
                      <Download className="h-4 w-4" />
                      .vit
                    </button>
                  </>
                )}

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".vit,.smis,.xml"
                  onChange={handleImportVitFile}
                  className="hidden"
                />
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  title="Import Seamly2D / OpenSloper .vit XML"
                  className="atelier-btn-secondary min-h-[40px] px-3 text-xs"
                >
                  <Upload className="h-4 w-4" />
                  Import .vit
                </button>
              </div>
            </div>

            {/* Multiple Measurement Records Switcher */}
            <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-linen-200 pt-3.5">
              <span className="text-xs font-bold text-[#665D54]">Saved Sets:</span>
              {records.map((r) => (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => void handleSelectExistingRecord(r.id)}
                  className={`min-h-[36px] rounded-xl border px-3 py-1 text-xs font-semibold transition-colors ${
                    selectedRecordId === r.id
                      ? "border-sindoor-600 bg-sindoor-50 text-sindoor-700"
                      : "border-linen-300 bg-white text-indigoTailor-800 hover:bg-linen-100"
                  }`}
                >
                  {r.record_label}{" "}
                  <span className="opacity-70">v{r.current_version}</span>
                </button>
              ))}
              <button
                type="button"
                id="btn-new-measurement-record"
                onClick={() => startNewRecord(unit)}
                className={`inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-dashed px-3 py-1 text-xs font-semibold transition-colors ${
                  selectedRecordId === "new"
                    ? "border-sindoor-600 bg-sindoor-50 text-sindoor-700"
                    : "border-brass-600 text-brass-700 hover:bg-brass-50"
                }`}
              >
                <Plus className="h-3.5 w-3.5" />
                New Measurement Record
              </button>
            </div>
          </div>

          {/* Mobile Collapsible Diagram Toggle */}
          <div className="lg:hidden">
            <button
              type="button"
              id="btn-toggle-mobile-diagram"
              onClick={() => setMobileDiagramOpen((o) => !o)}
              className="atelier-card flex min-h-[48px] w-full items-center justify-between px-4 py-3 text-sm font-bold text-indigoTailor-900"
            >
              <span className="inline-flex items-center gap-2">
                <Ruler className="h-4 w-4 text-sindoor-600" />
                {mobileDiagramOpen ? "Hide Front / Back / Side Diagram" : "Show Front / Back / Side Tape Diagram"}
              </span>
              {mobileDiagramOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
            </button>
            {mobileDiagramOpen && (
              <div className="mt-3">
                <MeasurementDiagram
                  activeView={diagramView}
                  onViewChange={setDiagramView}
                  activeField={activeFieldSpec}
                  onSelectPin={handleSelectPinFromDiagram}
                />
              </div>
            )}
          </div>

          {/* Main 2-Column Studio Grid */}
          <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
            {/* Left: Separated 4-Part Form + Custom Fields */}
            <form onSubmit={handleSave} className="space-y-5 lg:col-span-7 xl:col-span-8">
              {/* Record Label & Garment Context */}
              <div className="atelier-card grid grid-cols-1 gap-3 p-4 sm:grid-cols-2">
                <div>
                  <label htmlFor="input-record-label" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Measurement Record Name *
                  </label>
                  <input
                    id="input-record-label"
                    type="text"
                    required
                    value={recordLabel}
                    onChange={(e) => setRecordLabel(e.target.value)}
                    placeholder="e.g., Summer Punjabi Suit"
                    className="atelier-input"
                  />
                </div>
                <div>
                  <label htmlFor="input-garment-context" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                    Intended Garment <span className="font-normal text-[#665D54]">(optional)</span>
                  </label>
                  <input
                    id="input-garment-context"
                    type="text"
                    value={garmentContext}
                    onChange={(e) => setGarmentContext(e.target.value)}
                    placeholder="e.g., Straight Kurti, Saree Blouse, Patiala"
                    className="atelier-input"
                  />
                </div>
              </div>

              {/* 5-Tab Separated Measurement Navigation */}
              <div className="atelier-card overflow-hidden">
                <div className="flex overflow-x-auto border-b border-linen-300 bg-linen-50 p-1.5" role="tablist">
                  {(["body", "garment", "wearing_ease", "design_ease", "custom"] as StudioTab[]).map((tab) => {
                    const meta = TAB_META[tab];
                    const isActive = activeTab === tab;
                    return (
                      <button
                        key={tab}
                        type="button"
                        role="tab"
                        id={`studio-tab-${tab}`}
                        aria-selected={isActive}
                        onClick={() => setActiveTab(tab)}
                        className={`flex min-h-[44px] shrink-0 items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-bold transition-colors ${
                          isActive
                            ? "bg-sindoor-600 text-white shadow-sm"
                            : "text-indigoTailor-800 hover:bg-linen-200/70"
                        }`}
                      >
                        <span
                          className={`flex h-5 w-5 items-center justify-center rounded-full text-[11px] ${
                            isActive ? "bg-white/20 text-white" : "bg-linen-200 text-indigoTailor-900"
                          }`}
                        >
                          {meta.step}
                        </span>
                        {meta.short}
                      </button>
                    );
                  })}
                </div>

                {/* Active Section Explanation */}
                <div className="border-b border-linen-200 bg-linen-50/50 px-4 py-3.5 sm:px-5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                      {TAB_META[activeTab].title}
                    </h2>
                    <span className="rounded-full bg-brass-50 px-2.5 py-0.5 text-[11px] font-bold text-brass-700">
                      {TAB_META[activeTab].badge} · Entering in {unit}
                    </span>
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-[#665D54]">
                    {TAB_META[activeTab].subtitle}
                  </p>
                </div>

                {/* Measurement Inputs */}
                <div className="p-4 sm:p-5">
                  {activeTab !== "custom" ? (
                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                      {activeTab === "body" && (
                        <div>
                          <label htmlFor="field-weight_kg" className="mb-1 flex items-center justify-between text-xs font-semibold text-indigoTailor-900">
                            <span>Body Weight <span className="font-normal text-[#665D54]">(optional)</span></span>
                            <span className="text-[11px] text-[#8A7F73]">kg</span>
                          </label>
                          <input
                            id="field-weight_kg"
                            type="number"
                            step="0.1"
                            min="2"
                            max="350"
                            value={weightKg}
                            onChange={(e) => setWeightKg(e.target.value)}
                            placeholder="e.g., 60"
                            className="atelier-input tabular-nums"
                          />
                        </div>
                      )}

                      {currentTabFields.map((spec) => {
                        const [bucket, setBucket] = getBucketState(spec.category);
                        const val = bucket[spec.key] || "";
                        const hasWarning = warnings.some(
                          (w) => w.field === spec.key || w.related_fields.includes(spec.key),
                        );
                        return (
                          <div
                            key={spec.key}
                            className={`rounded-xl border p-3 transition-colors ${
                              activeFieldKey === spec.key
                                ? "border-sindoor-600/50 bg-sindoor-50/30"
                                : hasWarning
                                  ? "border-amber-300 bg-amber-50/40"
                                  : "border-linen-200 bg-white"
                            }`}
                          >
                            <label
                              htmlFor={`field-${spec.key}`}
                              className="flex items-start justify-between gap-2 text-xs font-bold text-indigoTailor-900"
                            >
                              <span>{spec.label}</span>
                              <span className="shrink-0 rounded bg-linen-100 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-[#665D54]">
                                {spec.diagram_view}
                              </span>
                            </label>
                            <p className="mb-2 text-[11px] text-[#786E63]">{spec.hindi_hint}</p>
                            <div className="relative">
                              <input
                                id={`field-${spec.key}`}
                                type="number"
                                step="0.25"
                                value={val}
                                onFocus={() => handleFocusField(spec.key)}
                                onChange={(e) =>
                                  setBucket((prev) => ({ ...prev, [spec.key]: e.target.value }))
                                }
                                placeholder={`Enter in ${unit}`}
                                className="atelier-input pr-12 tabular-nums"
                              />
                              <span className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-xs font-bold text-[#8A7F73]">
                                {unit}
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    /* Tab 5: Custom Measurements & Fitting Notes */
                    <div className="space-y-5">
                      {/* Quick-insert from Tailor's Saved Custom Field Library */}
                      {customFieldDefs.length > 0 && (
                        <div>
                          <p className="mb-2 text-xs font-bold text-indigoTailor-900">
                            Tap to add from your saved custom fields:
                          </p>
                          <div className="flex flex-wrap gap-2">
                            {customFieldDefs.map((def) => (
                              <button
                                key={def.id}
                                type="button"
                                onClick={() => addPresetCustomField(def)}
                                className="inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-linen-300 bg-linen-50 px-3 py-1 text-xs font-semibold text-indigoTailor-800 hover:bg-linen-200/70"
                              >
                                <Plus className="h-3.5 w-3.5 text-sindoor-600" />
                                {def.label}
                              </button>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Add Ad-Hoc Custom Measurement */}
                      <div className="rounded-xl border border-linen-300 bg-linen-50 p-3.5">
                        <p className="mb-2.5 text-xs font-bold text-indigoTailor-900">
                          Add a Custom Measurement to This Record
                        </p>
                        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-12">
                          <input
                            id="input-custom-label"
                            type="text"
                            value={newCustomLabel}
                            onChange={(e) => setNewCustomLabel(e.target.value)}
                            placeholder="Field name (e.g., Slit Start)"
                            className="atelier-input sm:col-span-5"
                          />
                          <select
                            id="select-custom-category"
                            value={newCustomCategory}
                            onChange={(e) => setNewCustomCategory(e.target.value as MeasurementCategory)}
                            className="atelier-input sm:col-span-3"
                          >
                            <option value="body">Body</option>
                            <option value="garment">Garment</option>
                            <option value="wearing_ease">Wearing Ease</option>
                            <option value="design_ease">Design Ease</option>
                          </select>
                          <input
                            id="input-custom-value"
                            type="number"
                            step="0.25"
                            value={newCustomValue}
                            onChange={(e) => setNewCustomValue(e.target.value)}
                            placeholder={`Value (${unit})`}
                            className="atelier-input tabular-nums sm:col-span-2"
                          />
                          <button
                            type="button"
                            id="btn-add-custom-row"
                            onClick={addAdHocCustomField}
                            className="atelier-btn-secondary sm:col-span-2"
                          >
                            <Plus className="h-4 w-4" />
                            Add
                          </button>
                        </div>
                      </div>

                      {/* Active Custom Measurements List */}
                      {customItems.length > 0 && (
                        <div className="space-y-2.5">
                          {customItems.map((item, idx) => (
                            <div
                              key={`${item.field_key}-${idx}`}
                              className="flex flex-wrap items-center gap-2.5 rounded-xl border border-linen-300 bg-white p-3"
                            >
                              <div className="min-w-[140px] flex-1">
                                <p className="text-xs font-bold text-indigoTailor-900">{item.label}</p>
                                <p className="text-[11px] capitalize text-brass-700">
                                  {item.category.replace("_", " ")}
                                </p>
                              </div>
                              <div className="relative w-28">
                                <input
                                  type="number"
                                  step="0.25"
                                  value={item.value}
                                  onChange={(e) =>
                                    setCustomItems((prev) =>
                                      prev.map((row, i) =>
                                        i === idx ? { ...row, value: e.target.value } : row,
                                      ),
                                    )
                                  }
                                  className="atelier-input pr-9 tabular-nums"
                                />
                                <span className="pointer-events-none absolute right-2.5 top-1/2 -translate-y-1/2 text-[11px] font-bold text-[#8A7F73]">
                                  {unit}
                                </span>
                              </div>
                              <button
                                type="button"
                                onClick={() =>
                                  setCustomItems((prev) => prev.filter((_, i) => i !== idx))
                                }
                                aria-label={`Remove ${item.label}`}
                                className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-red-200 text-red-700 hover:bg-red-50"
                              >
                                <Trash2 className="h-4 w-4" />
                              </button>
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Individual Fitting Notes & Change Reason */}
                      <div className="space-y-3">
                        <div>
                          <label htmlFor="textarea-fitting-notes" className="mb-1 block text-xs font-bold text-indigoTailor-900">
                            Individual Fitting Notes for This Record
                          </label>
                          <textarea
                            id="textarea-fitting-notes"
                            rows={3}
                            value={fittingNotes}
                            onChange={(e) => setFittingNotes(e.target.value)}
                            placeholder="e.g., Keep back neck 6.5 in with dori; prefers extra 0.5 in comfort in upper arm…"
                            className="atelier-input min-h-[90px]"
                          />
                        </div>
                        <div>
                          <label htmlFor="input-change-reason" className="mb-1 block text-xs font-bold text-indigoTailor-900">
                            History Log Note <span className="font-normal text-[#665D54]">(saved in measurement history)</span>
                          </label>
                          <input
                            id="input-change-reason"
                            type="text"
                            value={changeReason}
                            onChange={(e) => setChangeReason(e.target.value)}
                            placeholder="e.g., Updated waist before Diwali blouse stitching"
                            className="atelier-input"
                          />
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Transparent Body + Wearing Ease + Design Ease Preview */}
              <div className="atelier-card p-4">
                <p className="text-xs font-bold uppercase tracking-wide text-indigoTailor-800">
                  Live Ease Breakdown (Informational Preview — Raw Body Values Never Altered)
                </p>
                <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-3">
                  {easeSummaryRows.map((row) => (
                    <div key={row.label} className="rounded-xl border border-linen-200 bg-linen-50 p-3">
                      <p className="text-xs font-bold text-indigoTailor-900">{row.label}</p>
                      {row.hasBody ? (
                        <>
                          <p className="mt-1 tabular-nums text-sm font-bold text-sindoor-700">
                            {row.total} {unit}{" "}
                            <span className="text-[11px] font-normal text-[#665D54]">finished</span>
                          </p>
                          <p className="mt-0.5 tabular-nums text-[11px] text-[#665D54]">
                            Body {row.body} + Wear {row.wearing} + Design {row.design}
                          </p>
                        </>
                      ) : (
                        <p className="mt-1 text-xs text-[#8A7F73]">Enter body {row.label.toLowerCase()}</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Non-Destructive Validation Warnings Banner */}
              {warnings.length > 0 && (
                <div
                  id="validation-warnings-panel"
                  className="rounded-2xl border border-amber-300 bg-[#FEF8EE] p-4 shadow-sm"
                >
                  <div className="flex items-start gap-2.5">
                    <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
                    <div className="space-y-2">
                      <div>
                        <h3 className="text-sm font-bold text-amber-950">
                          Measurement Consistency Warnings ({warnings.length})
                        </h3>
                        <p className="text-xs text-amber-900">
                          Your measurements were saved <strong>exactly as entered</strong> — nothing
                          was changed automatically. Please double-check these items:
                        </p>
                      </div>
                      <ul className="space-y-2">
                        {warnings.map((w, idx) => (
                          <li
                            key={`${w.code}-${idx}`}
                            className="rounded-xl border border-amber-200 bg-white/90 p-3 text-xs"
                          >
                            <p className="flex items-center gap-1.5 font-bold text-amber-950">
                              <Info className="h-3.5 w-3.5 text-amber-700" />
                              {w.message}
                            </p>
                            <p className="mt-1 text-[#574E45]">{w.guidance}</p>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              )}

              {/* Feedback & Primary Save Action */}
              {saveMessage && (
                <div
                  id="save-success-banner"
                  className="flex items-center gap-2 rounded-xl border border-sage-600/30 bg-sage-50 px-4 py-3 text-sm font-semibold text-sage-700"
                >
                  <CheckCircle2 className="h-4 w-4 shrink-0" />
                  <span>{saveMessage}</span>
                </div>
              )}
              {error && (
                <div
                  role="alert"
                  className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-800"
                >
                  {error}
                </div>
              )}

              <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-xs text-[#665D54]">
                  Stored internally in exact millimetres (mm) with automatic version history.
                </p>
                <button
                  type="submit"
                  id="btn-save-measurements"
                  disabled={saving}
                  className="atelier-btn-primary w-full sm:w-auto sm:px-7"
                >
                  <Save className="h-4 w-4" />
                  {saving
                    ? "Saving…"
                    : selectedRecordId === "new"
                      ? "Save New Measurement Record"
                      : "Save Changes & Record History"}
                </button>
              </div>
            </form>

            {/* Right Desktop Sticky Anatomical Diagram */}
            <aside className="hidden lg:sticky lg:top-20 lg:col-span-5 lg:block xl:col-span-4">
              <MeasurementDiagram
                activeView={diagramView}
                onViewChange={setDiagramView}
                activeField={activeFieldSpec}
                onSelectPin={handleSelectPinFromDiagram}
              />
            </aside>
          </div>
        </div>
      )}

      {/* Measurement History & Diff Modal */}
      {historyOpen && (
        <div
          className="fixed inset-0 z-50 flex items-end justify-center bg-indigoTailor-900/40 p-0 backdrop-blur-[1px] sm:items-center sm:p-4"
          role="dialog"
          aria-modal="true"
          aria-label="Measurement History"
        >
          <div className="max-h-[88vh] w-full max-w-2xl overflow-y-auto rounded-t-3xl border border-linen-300 bg-white p-6 shadow-xl sm:rounded-2xl">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="font-serif text-xl font-bold text-indigoTailor-900">
                  Measurement Version History
                </h2>
                <p className="text-xs text-[#665D54]">
                  Immutable snapshots displayed in <strong>{unit}</strong>
                </p>
              </div>
              <button
                type="button"
                onClick={() => setHistoryOpen(false)}
                className="flex h-9 w-9 items-center justify-center rounded-xl text-[#665D54] hover:bg-linen-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {historyLoading ? (
              <p className="py-8 text-center text-sm text-[#665D54]">Loading history…</p>
            ) : historyEntries.length === 0 ? (
              <p className="py-8 text-center text-sm text-[#665D54]">No history entries yet.</p>
            ) : (
              <ol className="space-y-4">
                {historyEntries.map((entry) => (
                  <li
                    key={entry.id}
                    className="rounded-xl border border-linen-300 bg-linen-50 p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="rounded-full bg-indigoTailor-800 px-2.5 py-0.5 text-xs font-bold text-white">
                        Version {entry.version_number} · {entry.change_type}
                      </span>
                      <time className="tabular-nums text-xs text-[#665D54]">
                        {new Date(entry.recorded_at).toLocaleString()}
                      </time>
                    </div>
                    {entry.change_reason && (
                      <p className="mt-1.5 text-xs font-medium text-indigoTailor-900">
                        Note: {entry.change_reason}
                      </p>
                    )}

                    {entry.diff_json.length > 0 ? (
                      <ul className="mt-2.5 space-y-1.5 border-t border-linen-200 pt-2.5 text-xs">
                        {entry.diff_json.map((d, i) => (
                          <li key={i} className="flex flex-wrap items-center justify-between gap-2">
                            <span className="font-semibold text-[#2A2520]">
                              [{d.category}] {d.label || d.field.replaceAll("_", " ")}
                            </span>
                            <span className="tabular-nums text-[#574E45]">
                              {d.old_value_mm !== undefined || d.new_value_mm !== undefined
                                ? `${formatMm(d.old_value_mm, unit)} → ${formatMm(d.new_value_mm, unit)}`
                                : `${String(d.old_value ?? "—")} → ${String(d.new_value ?? "—")}`}
                            </span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="mt-2 text-xs text-[#665D54]">Initial baseline snapshot recorded.</p>
                    )}
                  </li>
                ))}
              </ol>
            )}
          </div>
        </div>
      )}
    </AppShell>
  );
}
