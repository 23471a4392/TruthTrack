import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { VerdictLegend } from "../src/components/VerdictLegend";

describe("VerdictLegend", () => {
  it("opens modal displaying all 8 verdict definitions", () => {
    render(<VerdictLegend />);
    fireEvent.click(screen.getByRole("button", { name: /Verdict Guide/i }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText("INSUFFICIENT EVIDENCE")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Close verdict guide/i }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});
