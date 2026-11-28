import type { UnitCode } from "./types";

export const MM_PER_INCH = 25.4;
export const MM_PER_CM = 10.0;

export function toMm(value: number, unit: UnitCode): number {
  const factor = unit === "in" ? MM_PER_INCH : MM_PER_CM;
  return Math.round(value * factor * 100) / 100;
}

export function fromMm(valueMm: number, unit: UnitCode, decimals = 2): number {
  const factor = unit === "in" ? MM_PER_INCH : MM_PER_CM;
  const pow = 10 ** decimals;
  return Math.round((valueMm / factor) * pow) / pow;
}

export function convertValue(value: number, fromUnit: UnitCode, toUnit: UnitCode): number {
  if (fromUnit === toUnit) return value;
  return fromMm(toMm(value, fromUnit), toUnit, 2);
}

export function convertRecordStrings(
  map: Record<string, string>,
  fromUnit: UnitCode,
  toUnit: UnitCode,
): Record<string, string> {
  if (fromUnit === toUnit) return map;
  const next: Record<string, string> = {};
  for (const [k, raw] of Object.entries(map)) {
    const trimmed = raw.trim();
    if (!trimmed) {
      next[k] = "";
      continue;
    }
    const parsed = Number(trimmed);
    next[k] = Number.isFinite(parsed) ? String(convertValue(parsed, fromUnit, toUnit)) : raw;
  }
  return next;
}

export function formatMm(valueMm: number | null | undefined, unit: UnitCode): string {
  if (valueMm === null || valueMm === undefined) return "—";
  return `${fromMm(valueMm, unit, 2)} ${unit}`;
}
