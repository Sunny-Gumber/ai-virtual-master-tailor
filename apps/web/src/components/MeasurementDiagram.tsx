"use client";

import React from "react";
import { AlertCircle, CheckCircle2, Ruler } from "lucide-react";
import type { DiagramView, MeasurementFieldSpec } from "@/lib/types";

interface MeasurementDiagramProps {
  activeView: DiagramView;
  onViewChange: (view: DiagramView) => void;
  activeField: MeasurementFieldSpec | null;
  onSelectPin: (fieldKey: string) => void;
}

interface PinGuide {
  pinId: string;
  fieldKey: string;
  shortLabel: string;
  kind: "horizontal" | "vertical" | "curve";
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  labelX: number;
  labelY: number;
}

const FRONT_GUIDES: PinGuide[] = [
  { pinId: "front-neck", fieldKey: "front_neck_depth", shortLabel: "Front Neck", kind: "vertical", x1: 112, y1: 68, x2: 120, y2: 102, labelX: 214, labelY: 82 },
  { pinId: "front-upper-bust", fieldKey: "upper_bust", shortLabel: "Upper Bust", kind: "horizontal", x1: 86, y1: 106, x2: 154, y2: 106, labelX: 222, labelY: 108 },
  { pinId: "front-bust", fieldKey: "bust", shortLabel: "Full Bust", kind: "horizontal", x1: 84, y1: 125, x2: 156, y2: 125, labelX: 222, labelY: 128 },
  { pinId: "front-under-bust", fieldKey: "under_bust", shortLabel: "Under Bust", kind: "horizontal", x1: 89, y1: 144, x2: 151, y2: 144, labelX: 222, labelY: 147 },
  { pinId: "front-waist", fieldKey: "waist", shortLabel: "Waist", kind: "horizontal", x1: 94, y1: 174, x2: 146, y2: 174, labelX: 220, labelY: 176 },
  { pinId: "front-wrist", fieldKey: "wrist", shortLabel: "Wrist", kind: "horizontal", x1: 52, y1: 222, x2: 67, y2: 222, labelX: 28, labelY: 225 },
  { pinId: "front-kurti-len", fieldKey: "kurti_length", shortLabel: "Kurti Len", kind: "vertical", x1: 106, y1: 68, x2: 106, y2: 302, labelX: 40, labelY: 274 },
  { pinId: "front-thigh", fieldKey: "thigh", shortLabel: "Thigh", kind: "horizontal", x1: 85, y1: 248, x2: 118, y2: 248, labelX: 218, labelY: 248 },
  { pinId: "front-inseam", fieldKey: "inseam", shortLabel: "Inseam", kind: "vertical", x1: 120, y1: 234, x2: 120, y2: 382, labelX: 218, labelY: 318 },
  { pinId: "front-knee", fieldKey: "knee", shortLabel: "Knee", kind: "horizontal", x1: 91, y1: 312, x2: 115, y2: 312, labelX: 38, labelY: 315 },
  { pinId: "front-ankle", fieldKey: "ankle", shortLabel: "Ankle", kind: "horizontal", x1: 96, y1: 380, x2: 112, y2: 380, labelX: 40, labelY: 382 },
];

const BACK_GUIDES: PinGuide[] = [
  { pinId: "back-shoulder", fieldKey: "shoulder_width", shortLabel: "Shoulder (Teera)", kind: "horizontal", x1: 74, y1: 80, x2: 166, y2: 80, labelX: 216, labelY: 74 },
  { pinId: "back-neck", fieldKey: "back_neck_depth", shortLabel: "Back Neck", kind: "vertical", x1: 110, y1: 68, x2: 120, y2: 118, labelX: 220, labelY: 116 },
  { pinId: "front-waist", fieldKey: "waist", shortLabel: "Back Waist", kind: "horizontal", x1: 94, y1: 174, x2: 146, y2: 174, labelX: 220, labelY: 176 },
  { pinId: "side-hip", fieldKey: "hip", shortLabel: "Full Hip", kind: "horizontal", x1: 81, y1: 220, x2: 159, y2: 220, labelX: 220, labelY: 222 },
];

const SIDE_GUIDES: PinGuide[] = [
  { pinId: "side-height", fieldKey: "height", shortLabel: "Full Height", kind: "vertical", x1: 42, y1: 20, x2: 42, y2: 396, labelX: 44, labelY: 13 },
  { pinId: "side-armhole", fieldKey: "armhole", shortLabel: "Armhole", kind: "curve", x1: 116, y1: 78, x2: 120, y2: 128, labelX: 214, labelY: 94 },
  { pinId: "side-upper-arm", fieldKey: "upper_arm", shortLabel: "Upper Arm", kind: "horizontal", x1: 105, y1: 132, x2: 131, y2: 132, labelX: 214, labelY: 134 },
  { pinId: "side-elbow", fieldKey: "elbow", shortLabel: "Elbow", kind: "horizontal", x1: 108, y1: 172, x2: 130, y2: 172, labelX: 214, labelY: 172 },
  { pinId: "side-sleeve-len", fieldKey: "sleeve_length", shortLabel: "Sleeve Len", kind: "vertical", x1: 120, y1: 80, x2: 124, y2: 222, labelX: 214, labelY: 204 },
  { pinId: "side-hip", fieldKey: "hip", shortLabel: "Full Hip", kind: "horizontal", x1: 88, y1: 220, x2: 152, y2: 220, labelX: 214, labelY: 224 },
  { pinId: "side-crotch", fieldKey: "crotch_depth", shortLabel: "Crotch (Seated)", kind: "vertical", x1: 158, y1: 174, x2: 158, y2: 242, labelX: 214, labelY: 248 },
  { pinId: "side-outseam", fieldKey: "outseam", shortLabel: "Outseam", kind: "vertical", x1: 84, y1: 174, x2: 84, y2: 382, labelX: 40, labelY: 290 },
  { pinId: "side-salwar-len", fieldKey: "salwar_length", shortLabel: "Salwar Len", kind: "vertical", x1: 156, y1: 178, x2: 156, y2: 390, labelX: 214, labelY: 326 },
];

export function MeasurementDiagram({
  activeView,
  onViewChange,
  activeField,
  onSelectPin,
}: MeasurementDiagramProps) {
  const guides =
    activeView === "front" ? FRONT_GUIDES : activeView === "back" ? BACK_GUIDES : SIDE_GUIDES;

  const isGuideActive = (g: PinGuide) =>
    activeField?.pin_id === g.pinId || activeField?.key === g.fieldKey;

  return (
    <div className="atelier-card overflow-hidden">
      {/* View Switcher Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-linen-300 bg-linen-50 px-4 py-3">
        <div className="flex items-center gap-2">
          <Ruler className="h-4 w-4 text-sindoor-600" />
          <h2 className="font-serif text-sm font-bold text-indigoTailor-900">
            Measuring Tape Guide
          </h2>
        </div>

        <div className="inline-flex rounded-xl border border-linen-300 bg-white p-0.5" role="tablist">
          {(["front", "back", "side"] as DiagramView[]).map((view) => (
            <button
              key={view}
              type="button"
              role="tab"
              aria-selected={activeView === view}
              id={`diagram-tab-${view}`}
              onClick={() => onViewChange(view)}
              className={`min-h-[34px] rounded-lg px-3 text-xs font-semibold capitalize transition-colors ${
                activeView === view
                  ? "bg-indigoTailor-800 text-white"
                  : "text-[#665D54] hover:text-indigoTailor-900"
              }`}
            >
              {view} View
            </button>
          ))}
        </div>
      </div>

      {/* Anatomical SVG Canvas */}
      <div className="bg-gradient-to-b from-[#FCF9F4] to-white px-3 py-4">
        <svg
          viewBox="0 0 264 412"
          className="mx-auto h-[320px] w-full max-w-[300px] sm:h-[360px]"
          role="img"
          aria-label={`Human body ${activeView} view diagram showing tailoring tape placement`}
        >
          {/* Soft Dressmaker Grid Backdrop */}
          <defs>
            <pattern id="tailorDots" width="16" height="16" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="0.8" fill="#DFD5C5" />
            </pattern>
          </defs>
          <rect x="6" y="6" width="252" height="400" rx="14" fill="url(#tailorDots)" opacity="0.55" />

          {/* FRONT OR BACK FIGURE */}
          {(activeView === "front" || activeView === "back") && (
            <g stroke="#2C3E50" strokeWidth="1.6" fill="#F6EFE6" strokeLinejoin="round">
              {/* Head & Neck */}
              <ellipse cx="120" cy="36" rx="16" ry="20" />
              <path d="M111 54 L111 69 Q120 73 129 69 L129 54 Z" />
              {/* Torso & Arms */}
              <path d="M111 68 L77 79 Q69 83 66 95 L53 216 Q52 225 58 228 Q64 228 67 219 L82 124 L86 132 Q88 156 95 174 Q82 198 81 224 L89 306 L96 382 Q98 394 108 394 Q114 394 115 382 L118 242 L122 242 L125 382 Q126 394 132 394 Q142 394 144 382 L151 306 L159 224 Q158 198 145 174 Q152 156 154 132 L158 124 L173 219 Q176 228 182 228 Q188 225 187 216 L174 95 Q171 83 163 79 L129 68 Z" />
              {/* Anatomical landmark cues */}
              {activeView === "front" ? (
                <g stroke="#B8A996" strokeWidth="1" fill="none">
                  <path d="M98 125 Q107 134 116 126" />
                  <path d="M124 126 Q133 134 142 125" />
                  <line x1="120" y1="74" x2="120" y2="232" strokeDasharray="2 4" />
                </g>
              ) : (
                <g stroke="#B8A996" strokeWidth="1" fill="none">
                  {/* Spine & Shoulder Blades */}
                  <line x1="120" y1="68" x2="120" y2="224" strokeDasharray="3 3" />
                  <path d="M94 94 Q102 114 112 108" />
                  <path d="M146 94 Q138 114 128 108" />
                </g>
              )}
            </g>
          )}

          {/* SIDE PROFILE FIGURE */}
          {activeView === "side" && (
            <g stroke="#2C3E50" strokeWidth="1.6" fill="#F6EFE6" strokeLinejoin="round">
              {/* Head & Neck */}
              <ellipse cx="118" cy="36" rx="15" ry="19" />
              <path d="M110 54 L110 70 L127 70 L126 54 Z" />
              {/* Side Body Silhouette (facing left) */}
              <path d="M110 70 Q97 82 95 102 Q89 122 93 136 Q100 154 100 174 Q92 198 92 222 Q96 266 102 312 L106 382 Q100 392 92 394 L126 394 Q132 392 132 382 L138 308 Q151 262 152 222 Q151 196 138 174 Q143 140 139 102 Q137 80 127 70 Z" />
              {/* Relaxed Side Arm Overlay */}
              <path
                d="M115 80 Q107 104 108 134 L110 176 L112 222 Q117 228 123 222 L127 174 Q131 136 128 100 Q126 82 115 80 Z"
                fill="#EFE5D8"
              />
              {/* Reference Floor Line */}
              <line x1="34" y1="396" x2="178" y2="396" stroke="#C5B9A8" strokeWidth="1.2" />
            </g>
          )}

          {/* MEASURING TAPE OVERLAYS */}
          {guides.map((g) => {
            const active = isGuideActive(g);
            const strokeColor = active ? "#9E3A26" : "#B57D24";
            const strokeWidth = active ? 2.8 : 1.5;
            return (
              <g
                key={`${activeView}-${g.pinId}`}
                onClick={() => onSelectPin(g.fieldKey)}
                className="cursor-pointer"
              >
                {g.kind === "curve" ? (
                  <ellipse
                    cx={g.x1 + 2}
                    cy={(g.y1 + g.y2) / 2}
                    rx="11"
                    ry="24"
                    fill="none"
                    stroke={strokeColor}
                    strokeWidth={strokeWidth}
                    strokeDasharray={active ? "4 2" : "3 3"}
                  />
                ) : (
                  <line
                    x1={g.x1}
                    y1={g.y1}
                    x2={g.x2}
                    y2={g.y2}
                    stroke={strokeColor}
                    strokeWidth={strokeWidth}
                    strokeDasharray={active ? "5 2" : "3 3"}
                  />
                )}
                {/* End dots */}
                <circle cx={g.x1} cy={g.y1} r={active ? 3.5 : 2.3} fill={strokeColor} />
                <circle cx={g.x2} cy={g.y2} r={active ? 3.5 : 2.3} fill={strokeColor} />

                {/* Interactive Label Chip */}
                <text
                  x={g.labelX}
                  y={g.labelY}
                  textAnchor="middle"
                  fontSize={active ? "9.5" : "8.2"}
                  fontWeight={active ? "700" : "600"}
                  fill={active ? "#9E3A26" : "#5A4F44"}
                >
                  {g.shortLabel}
                </text>
              </g>
            );
          })}
        </svg>
        <p className="mt-1 text-center text-[11px] text-[#665D54]">
          Tap any label on the figure or select an input field to see tape placement.
        </p>
      </div>

      {/* Active Field Tape Placement Card */}
      <div className="border-t border-linen-300 bg-linen-50 p-4">
        {activeField ? (
          <div className="space-y-2.5">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-wide text-sindoor-600">
                Active Guide · {activeField.category.replace("_", " ")}
              </p>
              <h3 className="font-serif text-base font-bold text-indigoTailor-900">
                {activeField.label}
              </h3>
              <p className="text-xs font-medium text-brass-700">{activeField.hindi_hint}</p>
            </div>

            <div className="space-y-2 rounded-xl border border-linen-300 bg-white p-3 text-xs leading-relaxed text-[#2A2520]">
              <p>
                <span className="font-bold text-indigoTailor-900">Where to place tape: </span>
                {activeField.tape_placement}
              </p>
              <p className="flex items-start gap-1.5 text-sage-700">
                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                <span>
                  <strong>Tape tension:</strong> {activeField.snugness}
                </span>
              </p>
              <p className="flex items-start gap-1.5 text-amber-800">
                <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                <span>
                  <strong>Avoid mistake:</strong> {activeField.common_mistake}
                </span>
              </p>
            </div>
          </div>
        ) : (
          <p className="text-xs text-[#665D54]">
            Click any measurement input to view exact tape-placement instructions in Front, Back, or
            Side view.
          </p>
        )}
      </div>
    </div>
  );
}
