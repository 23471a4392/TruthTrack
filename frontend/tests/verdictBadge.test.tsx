import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { VerdictBadge, getVerdictDescription } from "../src/components/VerdictBadge";

describe("VerdictBadge accessibility", () => {
  it("renders accessible label and keyboard focusability for verdicts", () => {
    render(<VerdictBadge verdict="MISLEADING" size="md" />);
    const badge = screen.getByLabelText(/Verdict MISLEADING:/i);
    expect(badge).toHaveAttribute("tabindex", "0");
    expect(badge).toHaveTextContent("MISLEADING");
  });

  it("falls back safely to UNVERIFIED description", () => {
    expect(getVerdictDescription(undefined)).toMatch(/No decisive confirming/i);
    expect(getVerdictDescription("TRUE")).toMatch(/authoritative primary evidence/i);
  });
});
