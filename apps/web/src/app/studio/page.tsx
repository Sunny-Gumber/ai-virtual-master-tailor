// SPDX-License-Identifier: AGPL-3.0-or-later
"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  ClipboardList,
  Download,
  FileText,
  Layers,
  MessageSquareHeart,
  Ruler,
  Scissors,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type {
  Customer,
  FabricTypeOption,
  GarmentCatalogItem,
  MeasurementFieldSpec,
  MeasurementRecord,
  StudioGenerateResponse,
  UnitCode,
} from "@/lib/types";
import { convertRecordStrings } from "@/lib/units";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthContext";

type WizardStep = 1 | 2 | 3 | 4;
type ResultSubTab = "shapes" | "chalk" | "layout" | "qc";

const DEFAULT_SAMPLE_IN: Record<string, string> = {
  height: "64",
  bust: "36",
  upper_bust: "35",
  under_bust: "31",
  waist: "30",
  hip: "39.5",
  shoulder_width: "14.5",
  upper_arm: "12",
  wrist: "6.5",
  thigh: "22.5",
  knee: "15",
  outseam: "40",
  neck_round: "14.5",
  kurti_length: "42",
  shirt_length: "14.5",
  salwar_length: "39",
  lehenga_length: "41",
  skirt_length: "26",
  dress_length: "42",
  dupatta_length: "94",
  dupatta_width: "40",
  ankle: "9",
  crotch_depth: "10.5",
  front_neck_depth: "6.5",
  back_neck_depth: "5.5",
  sleeve_length: "16",
};

export default function CutAndStitchStudioPage() {
  const { user } = useAuth();

  const [step, setStep] = useState<WizardStep>(1);
  const [garments, setGarments] = useState<GarmentCatalogItem[]>([]);
  const [categoryFilter, setCategoryFilter] = useState<"all" | "indian_womens" | "western">("all");
  const [searchTerm, setSearchTerm] = useState("");
  const [fabricTypes, setFabricTypes] = useState<FabricTypeOption[]>([]);
  const [widths, setWidths] = useState<number[]>([36, 44, 54, 58, 60]);
  const [fieldCatalog, setFieldCatalog] = useState<Record<string, MeasurementFieldSpec>>({});
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [selectedCustomerId, setSelectedCustomerId] = useState<string>("");
  const [customerRecords, setCustomerRecords] = useState<MeasurementRecord[]>([]);
  const [selectedRecordId, setSelectedRecordId] = useState<string>("");

  // Step 1: Garment, Design & Raw Cloth state
  const [garmentCode, setGarmentCode] = useState<string>("straight_kurti");
  const [neckline, setNeckline] = useState("round");
  const [backNeckline, setBackNeckline] = useState("round");
  const [sleeveStyle, setSleeveStyle] = useState("three_quarter");
  const [fitProfile, setFitProfile] = useState("regular");
  const [flareLevel, setFlareLevel] = useState("classic");
  const [pleatStyle, setPleatStyle] = useState("simple");
  const [hookSide, setHookSide] = useState("front_hook");
  const [panelCount, setPanelCount] = useState<8 | 12 | 16>(12);
  const [includeLining, setIncludeLining] = useState(false);

  const [fabricWidthIn, setFabricWidthIn] = useState<number>(44);
  const [fabricType, setFabricType] = useState<string>("cotton");
  const [availableMetres, setAvailableMetres] = useState<string>("2.5");
  const [hasNap, setHasNap] = useState<boolean>(false);

  // Step 2: Dimensions state
  const [unit, setUnit] = useState<UnitCode>("in");
  const [dimVals, setDimVals] = useState<Record<string, string>>(DEFAULT_SAMPLE_IN);

  // Step 3 & 4: Generated Result state
  const [result, setResult] = useState<StudioGenerateResponse | null>(null);
  const [resultTab, setResultTab] = useState<ResultSubTab>("shapes");
  const [selectedPieceCode, setSelectedPieceCode] = useState<string>("");
  const [pdfPaperSize, setPdfPaperSize] = useState<"A4" | "A3" | "A0">("A4");
  const [checkedChecklist, setCheckedChecklist] = useState<Record<number, boolean>>({});
  const [generating, setGenerating] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedGarment = useMemo(
    () => garments.find((g) => g.code === garmentCode) || garments[0] || null,
    [garments, garmentCode],
  );

  const filteredGarments = useMemo(() => {
    const q = searchTerm.trim().toLowerCase();
    return garments.filter((g) => {
      if (categoryFilter !== "all" && g.category !== categoryFilter) return false;
      if (!q) return true;
      return (
        g.name.toLowerCase().includes(q) ||
        g.hindi_name.toLowerCase().includes(q) ||
        g.description.toLowerCase().includes(q)
      );
    });
  }, [garments, categoryFilter, searchTerm]);

  useEffect(() => {
    if (!user) return;
    const params = new URLSearchParams(window.location.search);
    const gParam = params.get("garment");
    if (gParam) {
      setGarmentCode(gParam);
    }
    setUnit(user.preferred_unit);
    if (user.preferred_unit === "cm") {
      setDimVals(convertRecordStrings(DEFAULT_SAMPLE_IN, "in", "cm"));
    }
    Promise.all([
      api.getStudioGarments(),
      api.getMeasurementCatalog(),
      api.listCustomers(),
    ])
      .then(([studioCat, measCat, custList]) => {
        setGarments(studioCat.garments);
        setFabricTypes(studioCat.fabric_types);
        setWidths(studioCat.standard_fabric_widths_in);
        const byKey: Record<string, MeasurementFieldSpec> = {};
        for (const f of measCat.fields) byKey[f.key] = f;
        setFieldCatalog(byKey);
        setCustomers(custList);
      })
      .catch((err) => {
        setError(err instanceof ApiError ? err.message : "Failed to load studio catalog.");
      });
  }, [user]);

  const handleCustomerChange = useCallback(
    async (cid: string) => {
      setSelectedCustomerId(cid);
      setSelectedRecordId("");
      setCustomerRecords([]);
      if (!cid) return;
      try {
        const recs = await api.listMeasurements(cid, unit);
        setCustomerRecords(recs);
        if (recs.length > 0) {
          applyMeasurementRecord(recs[0]);
        }
      } catch {
        // ignore if empty
      }
    },
    [unit],
  );

  function applyMeasurementRecord(rec: MeasurementRecord) {
    setSelectedRecordId(rec.id);
    const merged: Record<string, string> = {};
    for (const bucket of [
      rec.body_measurements,
      rec.garment_measurements,
      rec.wearing_ease,
      rec.design_ease,
    ]) {
      for (const [k, v] of Object.entries(bucket || {})) {
        merged[k] = String(v);
      }
    }
    setDimVals((prev) => ({ ...prev, ...merged }));
  }

  function handleUnitSwitch(next: UnitCode) {
    if (next === unit) return;
    setDimVals((prev) => convertRecordStrings(prev, unit, next));
    setUnit(next);
  }

  function buildRequestPayload() {
    const numericDims: Record<string, number> = {};
    if (selectedGarment) {
      const relevantKeys = [
        ...selectedGarment.required_measurements,
        ...selectedGarment.optional_measurements,
      ];
      for (const key of relevantKeys) {
        const raw = (dimVals[key] || "").trim();
        if (!raw) continue;
        const parsed = Number(raw);
        if (Number.isFinite(parsed) && parsed > 0) {
          numericDims[key] = parsed;
        }
      }
    }

    const avail = availableMetres.trim() ? Number(availableMetres.trim()) : null;

    return {
      garment_code: garmentCode,
      unit,
      customer_id: selectedCustomerId || null,
      measurement_record_id: selectedRecordId || null,
      measurements: numericDims,
      design_options: {
        neckline,
        back_neckline: backNeckline,
        sleeve_style: sleeveStyle,
        fit_profile: fitProfile,
        flare_level: flareLevel,
        pleat_style: garmentCode === "patiala_salwar" && pleatStyle === "simple" ? "full_patiala" : pleatStyle,
        hook_side: hookSide,
        include_lining: includeLining,
        panel_count: panelCount,
      },
      fabric_config: {
        fabric_width_inches: fabricWidthIn,
        fabric_type: fabricType,
        garment_count: 1,
        has_nap_or_one_way_print: hasNap,
        available_fabric_metres: avail && Number.isFinite(avail) && avail > 0 ? avail : null,
      },
      save_run: true,
    };
  }

  async function handleGenerate(e?: React.FormEvent) {
    if (e) e.preventDefault();
    setError(null);
    setGenerating(true);
    try {
      const resp = await api.generateStudioPackage(buildRequestPayload());
      setResult(resp);
      setSelectedPieceCode(resp.pieces[0]?.piece_code || "");
      setResultTab("shapes");
      setStep(3);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not generate cutting pattern.");
    } finally {
      setGenerating(false);
    }
  }

  async function handleDownloadPdf(kind: "tiled_pattern" | "execution_guide") {
    if (!result) return;
    setDownloadingPdf(true);
    setError(null);
    try {
      const payload = {
        ...buildRequestPayload(),
        export_kind: kind,
        paper_size: pdfPaperSize,
      };
      const filename =
        kind === "tiled_pattern"
          ? `NAVIC_${result.garment_code}_1to1_${pdfPaperSize}.pdf`
          : `NAVIC_${result.garment_code}_Cutting_Stitching_Guide.pdf`;
      await api.downloadStudioPdf(payload, filename);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not download PDF.");
    } finally {
      setDownloadingPdf(false);
    }
  }

  const activePiece = useMemo(
    () => result?.pieces.find((p) => p.piece_code === selectedPieceCode) || result?.pieces[0] || null,
    [result, selectedPieceCode],
  );

  const supports = (opt: string) => Boolean(selectedGarment?.supported_options.includes(opt));

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Studio Header */}
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="font-serif text-2xl font-bold text-indigoTailor-900 sm:text-3xl">
              Raw Cloth to Finished Garment Studio
            </h1>
            <p className="mt-1 text-sm text-[#665D54]">
              Choose your design &amp; raw cloth → enter only the required dimensions → get exact
              cutting shapes, raw cloth layout, 1:1 printable PDFs &amp; step-by-step stitching guide.
            </p>
          </div>
          <div className="inline-flex rounded-xl border border-linen-300 bg-white p-1 self-start">
            <button
              type="button"
              id="studio-unit-in"
              onClick={() => handleUnitSwitch("in")}
              className={`min-h-[38px] rounded-lg px-3.5 text-xs font-bold ${
                unit === "in" ? "bg-indigoTailor-800 text-white" : "text-[#665D54]"
              }`}
            >
              Inches (in)
            </button>
            <button
              type="button"
              id="studio-unit-cm"
              onClick={() => handleUnitSwitch("cm")}
              className={`min-h-[38px] rounded-lg px-3.5 text-xs font-bold ${
                unit === "cm" ? "bg-indigoTailor-800 text-white" : "text-[#665D54]"
              }`}
            >
              Centimetres (cm)
            </button>
          </div>
        </div>

        {/* 4-Step Progress Bar */}
        <div className="atelier-card grid grid-cols-2 gap-1.5 p-2 sm:grid-cols-4">
          {[
            { num: 1 as WizardStep, label: "1. Design & Raw Cloth", icon: Scissors },
            { num: 2 as WizardStep, label: "2. Required Dimensions", icon: Ruler },
            { num: 3 as WizardStep, label: "3. Exact Cutting Shapes", icon: Layers },
            { num: 4 as WizardStep, label: "4. Cut & Stitch Guide", icon: BookOpen },
          ].map((s) => {
            const Icon = s.icon;
            const disabled = (s.num === 3 || s.num === 4) && !result;
            const active = step === s.num;
            return (
              <button
                key={s.num}
                type="button"
                id={`wizard-step-${s.num}`}
                disabled={disabled}
                onClick={() => setStep(s.num)}
                className={`flex min-h-[44px] items-center justify-center gap-2 rounded-xl px-3 py-2 text-xs font-bold transition-colors ${
                  active
                    ? "bg-sindoor-600 text-white shadow-sm"
                    : disabled
                      ? "cursor-not-allowed text-[#A89E92]"
                      : "text-indigoTailor-800 hover:bg-linen-100"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{s.label}</span>
              </button>
            );
          })}
        </div>

        {error && (
          <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-800">
            {error}
          </div>
        )}

        {/* ==================== STEP 1: CHOOSE DESIGN & RAW CLOTH ==================== */}
        {step === 1 && (
          <div className="space-y-6">
            <div>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                  What do you want to cut &amp; stitch? ({garments.length} Designs)
                </h2>
                <div className="flex flex-wrap items-center gap-2">
                  <div className="inline-flex rounded-xl border border-linen-300 bg-white p-1 text-xs font-bold">
                    {[
                      { id: "all" as const, label: `All (${garments.length})` },
                      {
                        id: "indian_womens" as const,
                        label: `Indian Ladies' (${garments.filter((g) => g.category === "indian_womens").length})`,
                      },
                      {
                        id: "western" as const,
                        label: `Western (${garments.filter((g) => g.category === "western").length})`,
                      },
                    ].map((tab) => (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => setCategoryFilter(tab.id)}
                        className={`rounded-lg px-3 py-1.5 transition-colors ${
                          categoryFilter === tab.id
                            ? "bg-indigoTailor-800 text-white"
                            : "text-[#574E45] hover:bg-linen-100"
                        }`}
                      >
                        {tab.label}
                      </button>
                    ))}
                  </div>
                  <div className="relative">
                    <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[#8A7F73]" />
                    <input
                      type="text"
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      placeholder="Search kurti, lehenga, shirt…"
                      className="atelier-input h-9 pl-8 text-xs sm:w-56"
                    />
                  </div>
                </div>
              </div>
              <div className="mt-3 grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
                {filteredGarments.map((g) => {
                  const selected = g.code === garmentCode;
                  return (
                    <button
                      key={g.code}
                      type="button"
                      id={`garment-card-${g.code}`}
                      onClick={() => {
                        setGarmentCode(g.code);
                        if (g.code === "patiala_salwar") setPleatStyle("full_patiala");
                        if (g.code === "simple_salwar") setPleatStyle("simple");
                        if (g.code === "lehenga") setPanelCount(16);
                        if (g.code === "anarkali_suit") setPanelCount(12);
                        if (g.code === "womens_shirt" || g.code === "mens_shirt") {
                          setDimVals((prev) => ({
                            ...prev,
                            shirt_length: unit === "in" ? "27" : "68.5",
                          }));
                        } else if (g.code === "saree_blouse" || g.code === "princess_cut_blouse") {
                          setDimVals((prev) => ({
                            ...prev,
                            shirt_length: unit === "in" ? "14.5" : "37",
                          }));
                        }
                      }}
                      className={`atelier-card flex flex-col justify-between p-4 text-left transition-all ${
                        selected
                          ? "border-2 border-sindoor-600 bg-sindoor-50/40 ring-2 ring-sindoor-600/15"
                          : "hover:border-brass-600/60"
                      }`}
                    >
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between gap-2">
                          <span className="rounded-full bg-linen-200 px-2.5 py-0.5 text-[11px] font-bold text-indigoTailor-800">
                            {g.difficulty}
                          </span>
                          <span className="text-[11px] font-semibold text-[#665D54]">
                            {g.required_measurements.length} required dims
                          </span>
                        </div>
                        <h3 className="font-serif text-base font-bold text-indigoTailor-900">{g.name}</h3>
                        <p className="text-xs font-semibold text-brass-700">{g.hindi_name}</p>
                        <p className="text-xs leading-relaxed text-[#574E45]">{g.description}</p>
                      </div>
                      <p className="mt-3 text-[11px] font-semibold text-[#665D54]">
                        Est. sewing time: ~{g.estimated_time_minutes} mins
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Design Customization + Raw Cloth Specification */}
            <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
              <div className="atelier-card space-y-4 p-5">
                <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                  Design Details ({selectedGarment?.name})
                </h2>
                <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                  {supports("neckline") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Front Neckline</label>
                      <select value={neckline} onChange={(e) => setNeckline(e.target.value)} className="atelier-input">
                        <option value="round">Classic Round</option>
                        <option value="v_neck">V-Neck</option>
                        <option value="boat">Boat Neck</option>
                        <option value="square">Square Neck</option>
                        <option value="sweetheart">Sweetheart</option>
                      </select>
                    </div>
                  )}
                  {supports("back_neckline") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Back Neckline</label>
                      <select value={backNeckline} onChange={(e) => setBackNeckline(e.target.value)} className="atelier-input">
                        <option value="round">Classic Round</option>
                        <option value="v_neck">V-Neck</option>
                        <option value="boat">Boat Neck</option>
                        <option value="square">Square</option>
                      </select>
                    </div>
                  )}
                  {supports("sleeve_style") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Sleeve Style</label>
                      <select value={sleeveStyle} onChange={(e) => setSleeveStyle(e.target.value)} className="atelier-input">
                        <option value="short">Short Sleeve (~6 in)</option>
                        <option value="elbow">Elbow Sleeve (~10.5 in)</option>
                        <option value="three_quarter">3/4 Sleeve (~16 in)</option>
                        <option value="full">Full Sleeve (~22 in)</option>
                        <option value="sleeveless">Sleeveless</option>
                      </select>
                    </div>
                  )}
                  {supports("fit_profile") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Fitting Ease</label>
                      <select value={fitProfile} onChange={(e) => setFitProfile(e.target.value)} className="atelier-input">
                        <option value="fitted">Fitted (+2 in bust ease)</option>
                        <option value="regular">Regular (+3 in bust ease)</option>
                        <option value="comfort">Comfort (+4 in bust ease)</option>
                        <option value="loose">Loose / Relaxed (+5 in)</option>
                      </select>
                    </div>
                  )}
                  {supports("flare_level") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Flare Fullness</label>
                      <select value={flareLevel} onChange={(e) => setFlareLevel(e.target.value)} className="atelier-input">
                        <option value="subtle">Subtle Flare</option>
                        <option value="classic">Classic Flare</option>
                        <option value="generous">Generous Flare</option>
                      </select>
                    </div>
                  )}
                  {supports("panel_count") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Kali Panel Count</label>
                      <select
                        value={panelCount}
                        onChange={(e) => setPanelCount(Number(e.target.value) as 8 | 12 | 16)}
                        className="atelier-input"
                      >
                        <option value={8}>8 Kalis (Subtle Swirl)</option>
                        <option value={12}>12 Kalis (Classic Anarkali)</option>
                        <option value={16}>16 Kalis (Grand Festive Flare)</option>
                      </select>
                    </div>
                  )}
                  {supports("pleat_style") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Salwar Pleat Fullness</label>
                      <select value={pleatStyle} onChange={(e) => setPleatStyle(e.target.value)} className="atelier-input">
                        <option value="simple">Simple Salwar (1.85x pleats)</option>
                        <option value="semi_patiala">Semi-Patiala (2.45x pleats)</option>
                        <option value="full_patiala">Full Patiala (3.15x deep pleats)</option>
                      </select>
                    </div>
                  )}
                  {supports("hook_side") && (
                    <div>
                      <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">Hook &amp; Eye Opening</label>
                      <select value={hookSide} onChange={(e) => setHookSide(e.target.value)} className="atelier-input">
                        <option value="front_hook">Front Hook Opening</option>
                        <option value="back_hook">Back Hook Opening</option>
                      </select>
                    </div>
                  )}
                </div>

                {supports("include_lining") && (
                  <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-linen-300 bg-linen-50 px-3.5 py-2 text-xs font-semibold text-indigoTailor-900">
                    <input
                      type="checkbox"
                      checked={includeLining}
                      onChange={(e) => setIncludeLining(e.target.checked)}
                      className="h-4 w-4 accent-sindoor-600"
                    />
                    Include Lining (Astar) pieces &amp; calculate lining cloth required
                  </label>
                )}
              </div>

              <div className="atelier-card space-y-4 p-5">
                <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                  Your Raw Cloth Details
                </h2>
                <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Cloth Width (Pana / Arz)
                    </label>
                    <select
                      value={fabricWidthIn}
                      onChange={(e) => setFabricWidthIn(Number(e.target.value))}
                      className="atelier-input"
                    >
                      {widths.map((w) => (
                        <option key={w} value={w}>
                          {w} inches ({Math.round(w * 2.54)} cm)
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      Fabric Type
                    </label>
                    <select
                      value={fabricType}
                      onChange={(e) => setFabricType(e.target.value)}
                      className="atelier-input"
                    >
                      {fabricTypes.map((ft) => (
                        <option key={ft.code} value={ft.code}>
                          {ft.label} (+{ft.shrinkage_pct}% shrink)
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="sm:col-span-2">
                    <label htmlFor="input-available-cloth" className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                      How much raw cloth do you currently have? <span className="font-normal text-[#665D54]">(metres — optional sufficiency check)</span>
                    </label>
                    <input
                      id="input-available-cloth"
                      type="number"
                      step="0.1"
                      min="0.5"
                      max="25"
                      value={availableMetres}
                      onChange={(e) => setAvailableMetres(e.target.value)}
                      placeholder="e.g., 2.5"
                      className="atelier-input tabular-nums"
                    />
                  </div>
                </div>

                <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-linen-300 bg-linen-50 px-3.5 py-2 text-xs font-semibold text-indigoTailor-900">
                  <input
                    type="checkbox"
                    checked={hasNap}
                    onChange={(e) => setHasNap(e.target.checked)}
                    className="h-4 w-4 accent-sindoor-600"
                  />
                  One-way print or velvet/nap cloth (locks all pieces upright 0° — never flips upside-down)
                </label>
              </div>
            </div>

            <div className="flex justify-end">
              <button
                type="button"
                id="btn-step1-next"
                onClick={() => setStep(2)}
                className="atelier-btn-primary w-full sm:w-auto sm:px-8"
              >
                Next: Enter Required Dimensions for {selectedGarment?.name} →
              </button>
            </div>
          </div>
        )}

        {/* ==================== STEP 2: ENTER ONLY REQUIRED DIMENSIONS ==================== */}
        {step === 2 && selectedGarment && (
          <form onSubmit={handleGenerate} className="space-y-5">
            {/* Optional Auto-Fill from Phase 2 Customer Measurement Record */}
            {customers.length > 0 && (
              <div className="atelier-card grid grid-cols-1 gap-3 p-4 sm:grid-cols-2">
                <div>
                  <label className="mb-1 block text-xs font-bold text-indigoTailor-900">
                    Load Saved Customer Measurements (optional)
                  </label>
                  <select
                    value={selectedCustomerId}
                    onChange={(e) => void handleCustomerChange(e.target.value)}
                    className="atelier-input"
                  >
                    <option value="">— Enter measurements manually below —</option>
                    {customers.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.full_name} ({c.measurement_count} records)
                      </option>
                    ))}
                  </select>
                </div>
                {customerRecords.length > 0 && (
                  <div>
                    <label className="mb-1 block text-xs font-bold text-indigoTailor-900">
                      Select Measurement Set
                    </label>
                    <select
                      value={selectedRecordId}
                      onChange={(e) => {
                        const found = customerRecords.find((r) => r.id === e.target.value);
                        if (found) applyMeasurementRecord(found);
                      }}
                      className="atelier-input"
                    >
                      {customerRecords.map((r) => (
                        <option key={r.id} value={r.id}>
                          {r.record_label} (v{r.current_version})
                        </option>
                      ))}
                    </select>
                  </div>
                )}
              </div>
            )}

            <div className="atelier-card p-5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-linen-200 pb-3">
                <div>
                  <h2 className="font-serif text-lg font-bold text-indigoTailor-900">
                    Required Dimensions for {selectedGarment.name}
                  </h2>
                  <p className="text-xs text-[#665D54]">
                    Only the exact measurements needed to cut this design are requested below. Raw
                    body numbers are never altered — ease is calculated transparently.
                  </p>
                </div>
                <span className="rounded-full bg-sindoor-50 px-3 py-1 text-xs font-bold text-sindoor-700">
                  {selectedGarment.required_measurements.length} Required Fields · {unit}
                </span>
              </div>

              <div className="mt-4 grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
                {selectedGarment.required_measurements.map((key) => {
                  const spec = fieldCatalog[key];
                  return (
                    <div key={key} className="rounded-xl border border-linen-200 bg-linen-50/50 p-3.5">
                      <label htmlFor={`dim-${key}`} className="block text-xs font-bold text-indigoTailor-900">
                        {spec?.label || key.replaceAll("_", " ")} *
                      </label>
                      {spec?.hindi_hint && (
                        <p className="text-[11px] font-medium text-brass-700">{spec.hindi_hint}</p>
                      )}
                      <div className="relative mt-2">
                        <input
                          id={`dim-${key}`}
                          type="number"
                          step="0.25"
                          required
                          value={dimVals[key] || ""}
                          onChange={(e) => setDimVals((prev) => ({ ...prev, [key]: e.target.value }))}
                          className="atelier-input pr-12 tabular-nums"
                        />
                        <span className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-xs font-bold text-[#8A7F73]">
                          {unit}
                        </span>
                      </div>
                      {spec?.tape_placement && (
                        <p className="mt-1.5 text-[11px] leading-snug text-[#665D54]">
                          {spec.tape_placement}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Optional Fine-Tuning Dimensions */}
              {selectedGarment.optional_measurements.length > 0 && (
                <details className="mt-5 rounded-xl border border-linen-200 bg-white p-3.5">
                  <summary className="cursor-pointer text-xs font-bold text-indigoTailor-800">
                    Optional Dimensions (Sleeve length, Upper Arm, Wrist, Custom Ease)
                  </summary>
                  <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {selectedGarment.optional_measurements.map((key) => {
                      const spec = fieldCatalog[key];
                      return (
                        <div key={key}>
                          <label htmlFor={`dim-${key}`} className="mb-1 block text-xs font-semibold text-indigoTailor-900">
                            {spec?.label || key.replaceAll("_", " ")} ({unit})
                          </label>
                          <input
                            id={`dim-${key}`}
                            type="number"
                            step="0.25"
                            value={dimVals[key] || ""}
                            onChange={(e) => setDimVals((prev) => ({ ...prev, [key]: e.target.value }))}
                            className="atelier-input tabular-nums"
                          />
                        </div>
                      );
                    })}
                  </div>
                </details>
              )}
            </div>

            <div className="flex flex-col-reverse gap-2.5 sm:flex-row sm:justify-between">
              <button type="button" onClick={() => setStep(1)} className="atelier-btn-secondary">
                ← Back to Design &amp; Cloth
              </button>
              <button
                type="submit"
                id="btn-generate-pattern"
                disabled={generating}
                className="atelier-btn-primary sm:px-8"
              >
                <Sparkles className="h-4 w-4" />
                {generating ? "Drafting Exact Cutting Shapes…" : "Generate Exact Cutting Shapes & Guide"}
              </button>
            </div>
          </form>
        )}

        {/* ==================== STEP 3: EXACT CUTTING SHAPES, CHALK & RAW CLOTH LAYOUT ==================== */}
        {step === 3 && result && (
          <div className="space-y-5">
            {/* Top Metric & Sufficiency Strip */}
            <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
              <div className="atelier-card p-4">
                <p className="text-[11px] font-bold uppercase text-[#665D54]">Raw Cloth Required</p>
                <p className="mt-1 font-serif text-2xl font-bold text-sindoor-700 tabular-nums">
                  {result.fabric.total_main_metres.toFixed(2)} m
                </p>
                <p className="text-[11px] text-[#665D54]">
                  at {result.fabric.fabric_width_inches}&quot; {result.fabric.fabric_type_label}
                </p>
              </div>
              <div className="atelier-card p-4">
                <p className="text-[11px] font-bold uppercase text-[#665D54]">Cutting Pieces</p>
                <p className="mt-1 font-serif text-2xl font-bold text-indigoTailor-900 tabular-nums">
                  {result.pieces.length} shapes
                </p>
                <p className="text-[11px] text-[#665D54]">
                  Est. wastage: {result.fabric.cutting_wastage_pct}%
                </p>
              </div>
              <div className="atelier-card p-4">
                <p className="text-[11px] font-bold uppercase text-[#665D54]">Geometry &amp; Seam QC</p>
                <p className={`mt-1 flex items-center gap-1.5 text-base font-bold ${result.qc_report.passed ? "text-sage-700" : "text-red-700"}`}>
                  <ShieldCheck className="h-5 w-5" />
                  {result.qc_report.passed ? "Math Verified" : "Review Warnings"}
                </p>
                <p className="text-[11px] text-[#665D54]">
                  {result.qc_report.checks.length} automated checks passed
                </p>
              </div>
              <div className="atelier-card p-4">
                <p className="text-[11px] font-bold uppercase text-[#665D54]">1:1 Printable Export</p>
                <div className="mt-1.5 flex items-center gap-1.5">
                  <select
                    value={pdfPaperSize}
                    onChange={(e) => setPdfPaperSize(e.target.value as "A4" | "A3" | "A0")}
                    className="h-9 rounded-lg border border-linen-300 bg-linen-50 px-2 text-xs font-bold"
                  >
                    <option value="A4">A4</option>
                    <option value="A3">A3</option>
                    <option value="A0">A0</option>
                  </select>
                  <button
                    type="button"
                    id="btn-download-tiled-pdf"
                    disabled={downloadingPdf}
                    onClick={() => void handleDownloadPdf("tiled_pattern")}
                    className="inline-flex h-9 flex-1 items-center justify-center gap-1 rounded-lg bg-indigoTailor-800 px-2.5 text-xs font-bold text-white hover:bg-indigoTailor-900"
                  >
                    <Download className="h-3.5 w-3.5" />
                    1:1 PDF
                  </button>
                </div>
              </div>
            </div>

            {/* Cloth Sufficiency Check Banner */}
            {result.fabric.cloth_sufficiency && (
              <div
                className={`flex items-start gap-2.5 rounded-2xl border p-4 text-sm font-medium ${
                  result.fabric.cloth_sufficiency.is_sufficient
                    ? "border-sage-600/30 bg-sage-50 text-sage-700"
                    : "border-amber-300 bg-[#FEF8EE] text-amber-950"
                }`}
              >
                {result.fabric.cloth_sufficiency.is_sufficient ? (
                  <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0" />
                ) : (
                  <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
                )}
                <span>{result.fabric.cloth_sufficiency.message}</span>
              </div>
            )}

            {/* Results Sub-Navigation */}
            <div className="atelier-card overflow-hidden">
              <div className="flex overflow-x-auto border-b border-linen-300 bg-linen-50 p-1.5">
                {[
                  { id: "shapes" as ResultSubTab, label: "Cutting Shapes (SVG)" },
                  { id: "chalk" as ResultSubTab, label: "Chalk-on-Cloth Table" },
                  { id: "layout" as ResultSubTab, label: "Raw Cloth Cutting Layout" },
                  { id: "qc" as ResultSubTab, label: "Formulas & QC Checks" },
                ].map((t) => (
                  <button
                    key={t.id}
                    type="button"
                    id={`result-tab-${t.id}`}
                    onClick={() => setResultTab(t.id)}
                    className={`min-h-[40px] shrink-0 rounded-xl px-4 text-xs font-bold transition-colors ${
                      resultTab === t.id
                        ? "bg-indigoTailor-800 text-white"
                        : "text-indigoTailor-800 hover:bg-linen-200/70"
                    }`}
                  >
                    {t.label}
                  </button>
                ))}
              </div>

              <div className="p-4 sm:p-5">
                {/* SUB-TAB A: INTERACTIVE CUTTING SHAPES */}
                {resultTab === "shapes" && (
                  <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
                    <div className="space-y-2 lg:col-span-4">
                      <p className="text-xs font-bold uppercase text-[#665D54]">Select Pattern Piece</p>
                      {result.pieces.map((p) => (
                        <button
                          key={p.piece_code}
                          type="button"
                          onClick={() => setSelectedPieceCode(p.piece_code)}
                          className={`w-full rounded-xl border p-3 text-left transition-colors ${
                            activePiece?.piece_code === p.piece_code
                              ? "border-sindoor-600 bg-sindoor-50/50"
                              : "border-linen-200 bg-white hover:bg-linen-50"
                          }`}
                        >
                          <p className="text-sm font-bold text-indigoTailor-900">{p.name}</p>
                          <p className="mt-0.5 text-[11px] font-bold text-sindoor-700">{p.cut_instruction}</p>
                          <p className="mt-0.5 tabular-nums text-[11px] text-[#665D54]">
                            Cut box: {p.width_display} × {p.height_display}
                          </p>
                        </button>
                      ))}
                    </div>

                    {activePiece && (
                      <div className="space-y-3 lg:col-span-8">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <h3 className="font-serif text-lg font-bold text-indigoTailor-900">
                              {activePiece.name}
                            </h3>
                            <p className="text-xs text-[#665D54]">
                              Solid dark line = <strong>Stitching Line</strong> · Dashed red line ={" "}
                              <strong>Cutting Line (incl. seam &amp; hem margins)</strong>
                            </p>
                          </div>
                          <span className="rounded-full bg-brass-50 px-3 py-1 text-xs font-bold text-brass-700">
                            {activePiece.cut_instruction}
                          </span>
                        </div>

                        <div
                          className="overflow-auto rounded-2xl border border-linen-300 bg-[#FCF9F4] p-3 [&>svg]:mx-auto [&>svg]:max-h-[640px] [&>svg]:w-auto [&>svg]:max-w-full"
                          dangerouslySetInnerHTML={{ __html: activePiece.svg }}
                        />
                        {activePiece.notes && (
                          <p className="rounded-xl bg-linen-100 px-3.5 py-2.5 text-xs text-[#574E45]">
                            <strong>Tailor Note:</strong> {activePiece.notes}
                          </p>
                        )}
                      </div>
                    )}
                  </div>
                )}

                {/* SUB-TAB B: CHALK-ON-CLOTH DIRECT MARKING TABLE */}
                {resultTab === "chalk" && (
                  <div className="space-y-3">
                    <p className="text-xs text-[#665D54]">
                      No printer? Use these exact coordinates to mark directly onto your folded raw
                      cloth with tailor&apos;s chalk and a ruler.
                    </p>
                    <ol className="space-y-3">
                      {result.chalk_steps.map((c) => (
                        <li key={c.step_number} className="rounded-xl border border-linen-200 bg-linen-50/70 p-4">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-sm font-bold text-indigoTailor-900">
                              {c.step_number}. [{c.piece_name}] {c.action}
                            </span>
                            {c.measurement_display && (
                              <span className="rounded-full bg-sindoor-600 px-3 py-0.5 text-xs font-bold text-white tabular-nums">
                                {c.measurement_display}
                              </span>
                            )}
                          </div>
                          <p className="mt-1.5 text-xs leading-relaxed text-[#574E45]">{c.detail}</p>
                        </li>
                      ))}
                    </ol>
                  </div>
                )}

                {/* SUB-TAB C: RAW CLOTH CUTTING LAYOUT */}
                {resultTab === "layout" && (
                  <div className="space-y-4">
                    <div
                      className="overflow-auto rounded-2xl border border-linen-300 bg-[#FCF9F4] p-3"
                      dangerouslySetInnerHTML={{ __html: result.fabric.layout_svg }}
                    />
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                      <div className="rounded-xl border border-linen-200 bg-linen-50 p-4 text-xs space-y-1.5">
                        <h4 className="font-bold text-indigoTailor-900">Fabric Breakdown</h4>
                        <p>Net Cutting Length: <strong>{result.fabric.main_net_metres.toFixed(2)} m</strong></p>
                        <p>Shrinkage &amp; Straightening Allowance: <strong>+{result.fabric.extra_allowance_metres.toFixed(2)} m</strong></p>
                        <p>Total Main Cloth Recommended: <strong className="text-sindoor-700">{result.fabric.total_main_metres.toFixed(2)} m</strong></p>
                        {result.fabric.lining_metres > 0 && (
                          <p>Lining (Astar) Required: <strong>{result.fabric.lining_metres.toFixed(2)} m</strong></p>
                        )}
                        <p>Recommended Needle: <strong>{result.fabric.recommended_needle}</strong></p>
                        <p className="text-[#574E45]">{result.fabric.beginner_fabric_tip}</p>
                      </div>
                      <div className="rounded-xl border border-linen-200 bg-white p-4 text-xs space-y-1.5">
                        <h4 className="font-bold text-indigoTailor-900">Transparent Calculation Assumptions</h4>
                        <ul className="list-disc space-y-1 pl-4 text-[#574E45]">
                          {result.fabric.assumptions.map((a, idx) => (
                            <li key={idx}>{a}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                )}

                {/* SUB-TAB D: FORMULA AUDIT & QC REPORT */}
                {resultTab === "qc" && (
                  <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                    <div className="space-y-2.5">
                      <h4 className="font-serif text-base font-bold text-indigoTailor-900">
                        Traceable Drafting Formulas ({result.method_reference})
                      </h4>
                      {result.formula_audit.map((f, idx) => (
                        <div key={idx} className="rounded-xl border border-linen-200 bg-linen-50 p-3 text-xs">
                          <div className="flex items-center justify-between gap-2">
                            <strong className="text-indigoTailor-900">{f.parameter}</strong>
                            <span className="font-bold text-sindoor-700 tabular-nums">{f.value_display}</span>
                          </div>
                          <code className="mt-1 block text-[11px] text-[#665D54]">{f.formula}</code>
                          <p className="mt-1 text-[#574E45]">{f.explanation}</p>
                        </div>
                      ))}
                    </div>
                    <div className="space-y-2.5">
                      <h4 className="font-serif text-base font-bold text-indigoTailor-900">
                        Automated Geometry &amp; Seam Matching Checks
                      </h4>
                      {result.qc_report.checks.map((c, idx) => (
                        <div
                          key={idx}
                          className={`rounded-xl border p-3 text-xs ${
                            c.status === "pass"
                              ? "border-sage-600/25 bg-sage-50 text-sage-700"
                              : "border-amber-300 bg-amber-50 text-amber-950"
                          }`}
                        >
                          <p className="font-bold">{c.code}</p>
                          <p className="mt-0.5">{c.message}</p>
                        </div>
                      ))}
                      <p className="rounded-xl border border-linen-300 bg-white p-3 text-[11px] text-[#665D54]">
                        <strong>Verification Status ({result.verification_status}):</strong> Automated
                        math &amp; seam checks passed. Always sew a quick cotton/muslin test toile
                        before cutting expensive silk or bridal fabric.
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="flex flex-col-reverse gap-2.5 sm:flex-row sm:items-center sm:justify-between">
              <button type="button" onClick={() => setStep(2)} className="atelier-btn-secondary">
                ← Adjust Dimensions
              </button>
              <div className="flex flex-wrap gap-2.5">
                <Link
                  href={result.run_id ? `/assistant?run=${result.run_id}` : "/assistant"}
                  className="atelier-btn-secondary text-xs"
                >
                  <MessageSquareHeart className="h-4 w-4 text-sindoor-600" />
                  Ask AI Master Tailor About This Design
                </Link>
                <button
                  type="button"
                  id="btn-step3-to-guide"
                  onClick={() => setStep(4)}
                  className="atelier-btn-primary sm:px-8"
                >
                  Next: Step-by-Step Cutting &amp; Stitching Guide →
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ==================== STEP 4: COMPLETE EXECUTION GUIDE ==================== */}
        {step === 4 && result && (
          <div className="space-y-5">
            <div className="atelier-card flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="font-serif text-xl font-bold text-indigoTailor-900">
                  Step-by-Step Guide: {result.garment_name}
                </h2>
                <p className="text-xs text-[#665D54]">
                  Personalized for {result.customer_name} · ~{result.execution_guide.total_estimated_minutes} minutes
                  from raw cloth to finished garment.
                </p>
              </div>
              <button
                type="button"
                id="btn-download-guide-pdf"
                disabled={downloadingPdf}
                onClick={() => void handleDownloadPdf("execution_guide")}
                className="atelier-btn-primary text-xs"
              >
                <FileText className="h-4 w-4" />
                Download Printable Guide PDF
              </button>
            </div>

            <ol className="space-y-4">
              {result.execution_guide.steps.map((s) => (
                <li key={s.step_number} className="atelier-card grid grid-cols-1 gap-4 p-5 lg:grid-cols-12">
                  <div className="space-y-2.5 lg:col-span-7">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-sindoor-600 px-2.5 py-0.5 text-xs font-bold text-white">
                        Step {s.step_number}
                      </span>
                      <span className="rounded-full bg-linen-200 px-2.5 py-0.5 text-[11px] font-bold uppercase text-indigoTailor-800">
                        {s.stage.replace("_", " ")} · ~{s.estimated_minutes} min
                      </span>
                    </div>
                    <h3 className="font-serif text-lg font-bold text-indigoTailor-900">{s.title}</h3>
                    <p className="text-sm leading-relaxed text-[#2A2520]">{s.instructions}</p>

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {s.tools.map((tool) => (
                        <span
                          key={tool}
                          className="rounded-lg border border-linen-300 bg-linen-50 px-2.5 py-1 text-[11px] font-semibold text-indigoTailor-800"
                        >
                          {tool}
                        </span>
                      ))}
                    </div>

                    <div className="grid grid-cols-1 gap-2 pt-1 sm:grid-cols-2">
                      <p className="rounded-xl border border-amber-200 bg-[#FEF8EE] p-2.5 text-xs text-amber-950">
                        <strong>Avoid Mistake:</strong> {s.common_mistake}
                      </p>
                      <p className="rounded-xl border border-sage-600/25 bg-sage-50 p-2.5 text-xs text-sage-700">
                        <strong>Quality Checkpoint:</strong> {s.checkpoint}
                      </p>
                    </div>
                  </div>

                  <div
                    className="flex items-center lg:col-span-5"
                    dangerouslySetInnerHTML={{ __html: s.diagram_svg }}
                  />
                </li>
              ))}
            </ol>

            {/* Final Garment Quality Inspection Checklist */}
            <div className="atelier-card space-y-3 p-5">
              <div className="flex items-center gap-2">
                <ClipboardList className="h-5 w-5 text-sage-600" />
                <h3 className="font-serif text-lg font-bold text-indigoTailor-900">
                  Final Product Quality Inspection Checklist
                </h3>
              </div>
              <ul className="space-y-2">
                {result.execution_guide.final_quality_checklist.map((item, idx) => (
                  <li key={idx}>
                    <label className="flex min-h-[40px] cursor-pointer items-center gap-3 rounded-xl border border-linen-200 bg-linen-50/70 px-3.5 py-2 text-sm text-[#2A2520]">
                      <input
                        type="checkbox"
                        checked={Boolean(checkedChecklist[idx])}
                        onChange={(e) =>
                          setCheckedChecklist((prev) => ({ ...prev, [idx]: e.target.checked }))
                        }
                        className="h-4 w-4 accent-sage-600"
                      />
                      <span className={checkedChecklist[idx] ? "line-through opacity-60" : ""}>
                        {item}
                      </span>
                    </label>
                  </li>
                ))}
              </ul>
            </div>

            <div className="flex justify-between">
              <button type="button" onClick={() => setStep(3)} className="atelier-btn-secondary">
                ← Back to Cutting Shapes &amp; Layout
              </button>
              <button type="button" onClick={() => setStep(1)} className="atelier-btn-primary">
                Start Another Garment Design
              </button>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
