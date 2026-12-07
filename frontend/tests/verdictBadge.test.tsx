import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ImportanceBadge, VerdictBadge, getVerdictDescription } from "../src/components/VerdictBadge";

describe("VerdictBadge accessibility and descriptions", () => {
  it("returns explicit descriptions for known and unknown verdicts", () => {
    expect(getVerdictDescription("TRUE")).toContain("independent authoritative");
    expect(getVerdictDescription("MISLEADING")).toContain("selective");
    expect(getVerdictDescription("UNKNOWN_VALUE")).toContain("No decisive");
    expect(getVerdictDescription(null)).toContain("No decisive");
  });

  it("renders accessible status badge with aria-label and keyboard focus support", () => {
    render(<VerdictBadge verdict="FALSE" size="md" />);
    const badge = screen.getByRole("status");
    expect(badge).toHaveTextContent("FALSE");
    expect(badge).toHaveAttribute("tabindex", "0");
    expect(badge.getAttribute("aria-label")).toContain("Verdict: FALSE");
  });

  it("renders importance badge", () => {
    render(<ImportanceBadge importance="high" />);
    expect(screen.getByText(/high priority/i)).toBeInTheDocument();
  });
});
