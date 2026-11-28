import { describe, expect, it } from "vitest";
import { convertRecordStrings, convertValue, fromMm, toMm } from "./units";

describe("measurement unit conversions", () => {
  it("converts exact inches and centimetres via canonical mm", () => {
    expect(toMm(1, "in")).toBe(25.4);
    expect(toMm(36, "in")).toBe(914.4);
    expect(fromMm(914.4, "cm")).toBe(91.44);
    expect(fromMm(914.4, "in")).toBe(36);
  });

  it("converts live form string maps between in and cm cleanly", () => {
    const inVals = { bust: "36", waist: "30.5", empty: "" };
    const cmVals = convertRecordStrings(inVals, "in", "cm");
    expect(cmVals.bust).toBe("91.44");
    expect(cmVals.waist).toBe("77.47");
    expect(cmVals.empty).toBe("");

    const backToIn = convertRecordStrings(cmVals, "cm", "in");
    expect(backToIn.bust).toBe("36");
    expect(backToIn.waist).toBe("30.5");
  });

  it("preserves exact value when source and target units match", () => {
    expect(convertValue(14.75, "in", "in")).toBe(14.75);
  });
});
