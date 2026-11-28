"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Plus, SlidersHorizontal, Trash2 } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type { CustomFieldDefinition, MeasurementCategory, UnitCode } from "@/lib/types";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";

const CATEGORY_LABELS: Record<MeasurementCategory, string> = {
  body: "Body Measurement",
  garment: "Garment Length / Depth",
  wearing_ease: "Wearing Ease",
  design_ease: "Design Ease",
};

export default function CustomFieldsPage() {
  const { user } = useAuth();
  const [fields, setFields] = useState<CustomFieldDefinition[]>([]);
  const [loading, setLoading] = useState(true);
  const [label, setLabel] = useState("");
  const [category, setCategory] = useState<MeasurementCategory>("body");
  const [defaultUnit, setDefaultUnit] = useState<UnitCode>("in");
  const [guidance, setGuidance] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canWrite = user?.role !== "boutique_staff";

  const loadFields = useCallback(async () => {
    setLoading(true);
    try {
      setFields(await api.listCustomFields());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load custom fields.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      setDefaultUnit(user.preferred_unit);
      void loadFields();
    }
  }, [user, loadFields]);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await api.createCustomField({
        label,
        category,
        default_unit: defaultUnit,
        guidance: guidance || null,
      });
      setLabel("");
      setGuidance("");
      await loadFields();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not create field.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(id: string) {
    try {
      await api.deleteCustomField(id);
      await loadFields();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete field.");
    }
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
            Custom Measurement Fields
          </h1>
          <p className="mt-1 text-sm text-[#665D54]">
            Define reusable tailoring fields (such as Apex-to-Apex, Salwar Belt Height, or Slit
            Start) that can be added to any customer&apos;s measurement record.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Create Form */}
          <div className="lg:col-span-5">
            <div className="atelier-card p-5">
              <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                Add Reusable Field
              </h2>
              {!canWrite ? (
                <p className="mt-3 rounded-xl bg-amber-50 p-3 text-xs text-amber-900">
                  Your account role (<strong>Boutique Staff</strong>) can view and use custom fields
                  inside customer measurement records, while tailors and admins manage global field
                  definitions.
                </p>
              ) : (
                <form onSubmit={handleCreate} className="mt-4 space-y-4">
                  <div>
                    <label htmlFor="cf-label" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Field Name *
                    </label>
                    <input
                      id="cf-label"
                      type="text"
                      required
                      value={label}
                      onChange={(e) => setLabel(e.target.value)}
                      placeholder="e.g., Bust Point to Bust Point (Apex)"
                      className="atelier-input"
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label htmlFor="cf-cat" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                        Category
                      </label>
                      <select
                        id="cf-cat"
                        value={category}
                        onChange={(e) => setCategory(e.target.value as MeasurementCategory)}
                        className="atelier-input"
                      >
                        <option value="body">Body Measurement</option>
                        <option value="garment">Garment Length</option>
                        <option value="wearing_ease">Wearing Ease</option>
                        <option value="design_ease">Design Ease</option>
                      </select>
                    </div>
                    <div>
                      <label htmlFor="cf-unit" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                        Default Unit
                      </label>
                      <select
                        id="cf-unit"
                        value={defaultUnit}
                        onChange={(e) => setDefaultUnit(e.target.value as UnitCode)}
                        className="atelier-input"
                      >
                        <option value="in">Inches (in)</option>
                        <option value="cm">Centimetres (cm)</option>
                      </select>
                    </div>
                  </div>

                  <div>
                    <label htmlFor="cf-guide" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Tape Placement Note <span className="font-normal text-[#665D54]">(optional)</span>
                    </label>
                    <textarea
                      id="cf-guide"
                      rows={3}
                      value={guidance}
                      onChange={(e) => setGuidance(e.target.value)}
                      placeholder="Explain where to place the measuring tape for this custom measurement…"
                      className="atelier-input min-h-[80px]"
                    />
                  </div>

                  {error && (
                    <p className="rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
                      {error}
                    </p>
                  )}

                  <button type="submit" id="btn-create-custom-field" disabled={saving} className="atelier-btn-primary w-full">
                    <Plus className="h-4 w-4" />
                    {saving ? "Saving…" : "Save Custom Field"}
                  </button>
                </form>
              )}
            </div>
          </div>

          {/* Saved Fields List */}
          <div className="lg:col-span-7">
            <div className="atelier-card p-5">
              <div className="flex items-center justify-between">
                <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                  Your Custom Fields ({fields.length})
                </h2>
                <SlidersHorizontal className="h-4 w-4 text-[#8A7F73]" />
              </div>

              {loading ? (
                <div className="mt-4 h-32 animate-pulse rounded-xl bg-linen-100" />
              ) : fields.length === 0 ? (
                <p className="mt-4 rounded-xl bg-linen-100 p-5 text-sm text-[#665D54]">
                  No custom fields defined yet. Add your boutique&apos;s special measurements on the
                  left and they will appear automatically in every customer&apos;s Measurement Studio.
                </p>
              ) : (
                <ul className="mt-4 divide-y divide-linen-200">
                  {fields.map((f) => (
                    <li key={f.id} className="flex items-start justify-between gap-3 py-3.5">
                      <div>
                        <p className="text-sm font-bold text-indigoTailor-900">{f.label}</p>
                        <p className="mt-0.5 text-xs text-[#665D54]">
                          <span className="font-semibold text-brass-700">
                            {CATEGORY_LABELS[f.category]}
                          </span>{" "}
                          · Key: <code className="rounded bg-linen-100 px-1 py-0.5">{f.field_key}</code> · Default{" "}
                          {f.default_unit}
                        </p>
                        {f.guidance && (
                          <p className="mt-1 text-xs text-[#574E45]">{f.guidance}</p>
                        )}
                      </div>
                      {canWrite && (
                        <button
                          type="button"
                          onClick={() => handleDelete(f.id)}
                          aria-label={`Delete ${f.label}`}
                          className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-red-200 text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
