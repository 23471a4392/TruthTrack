import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { SourceTierBadge } from "../src/components/SourceTierBadge";

describe("SourceTierBadge", () => {
  it("distinguishes primary, factcheck, and secondary sources", () => {
    const { rerender } = render(<SourceTierBadge tier="primary" />);
    expect(screen.getByText("Primary Source")).toBeInTheDocument();

    rerender(<SourceTierBadge tier="factcheck" />);
    expect(screen.getByText("Fact-Check Registry")).toBeInTheDocument();

    rerender(<SourceTierBadge tier="secondary" />);
    expect(screen.getByText("Secondary Reporting")).toBeInTheDocument();
  });
});
