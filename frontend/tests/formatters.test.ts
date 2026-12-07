import { describe, it, expect } from "vitest";
import { computeReadingMinutes, formatConfidencePct, formatShortDate, truncateText } from "../src/utils/formatters";

describe("formatters", () => {
  it("formats dates, confidence percentages, reading time, and truncated text", () => {
    expect(formatShortDate(null)).toBe("Undated");
    expect(formatConfidencePct(0.846)).toBe("85%");
    expect(formatConfidencePct(1.5)).toBe("100%");
    expect(computeReadingMinutes(0)).toBe(0);
    expect(computeReadingMinutes(450)).toBe(3);
    expect(truncateText("Hello world", 20)).toBe("Hello world");
    expect(truncateText("A very long editorial headline for truncation", 15).endsWith("…")).toBe(true);
  });
});
