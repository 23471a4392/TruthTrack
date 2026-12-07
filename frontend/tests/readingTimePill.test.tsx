import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ReadingTimePill } from "../src/components/ReadingTimePill";

describe("ReadingTimePill", () => {
  it("computes and displays reading time for non-empty articles", () => {
    const { container, rerender } = render(<ReadingTimePill wordCount={0} />);
    expect(container.firstChild).toBeNull();

    rerender(<ReadingTimePill wordCount={440} />);
    expect(screen.getByText(/2 min read \(440 words\)/i)).toBeInTheDocument();
  });
});
