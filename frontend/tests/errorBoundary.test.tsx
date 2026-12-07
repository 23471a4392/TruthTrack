import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ErrorBoundary } from "../src/components/ErrorBoundary";

function Boom({ shouldThrow }: { shouldThrow: boolean }) {
  if (shouldThrow) {
    throw new Error("Rendered crash simulation");
  }
  return <p>Healthy editorial content</p>;
}

describe("ErrorBoundary", () => {
  it("catches child exceptions and recovers when Try again is clicked", () => {
    const spy = vi.spyOn(console, "error").mockImplementation(() => {});
    let shouldThrow = true;

    const { rerender } = render(
      <ErrorBoundary fallbackTitle="Workspace recovery">
        <Boom shouldThrow={shouldThrow} />
      </ErrorBoundary>
    );

    expect(screen.getByRole("alert")).toBeInTheDocument();
    expect(screen.getByText("Workspace recovery")).toBeInTheDocument();
    expect(screen.getByText("Rendered crash simulation")).toBeInTheDocument();

    shouldThrow = false;
    rerender(
      <ErrorBoundary fallbackTitle="Workspace recovery">
        <Boom shouldThrow={false} />
      </ErrorBoundary>
    );
    fireEvent.click(screen.getByRole("button", { name: /try again/i }));

    expect(screen.getByText("Healthy editorial content")).toBeInTheDocument();
    spy.mockRestore();
  });
});
