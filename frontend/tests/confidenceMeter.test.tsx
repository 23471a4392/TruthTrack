import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ConfidenceMeter } from "../src/components/ConfidenceMeter";

describe("ConfidenceMeter", () => {
  it("renders accessible progressbar and clarifies coverage vs truth", () => {
    render(<ConfidenceMeter level="high" score={0.86} />);
    const bar = screen.getByRole("progressbar");
    expect(bar).toHaveAttribute("aria-valuenow", "86");
    expect(screen.getByText(/Coverage ≠ Truth/i)).toBeInTheDocument();
  });
});
