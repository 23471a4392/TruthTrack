import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ErrorBoundary } from "../src/components/ErrorBoundary";

function CrashOnce({ shouldCrash }: { shouldCrash: boolean }) {
  if (shouldCrash) {
    throw new Error("Simulated chart crash");
  }
  return <p>Recovered cleanly</p>;
}

describe("ErrorBoundary", () => {
  it("catches render errors and recovers when Try Again is clicked", () => {
    const spy = vi.spyOn(console, "error").mockImplementation(() => {});
    const { rerender } = render(
      <ErrorBoundary>
        <CrashOnce shouldCrash={true} />
      </ErrorBoundary>
    );

    expect(screen.getByRole("alert")).toHaveTextContent(/Simulated chart crash/i);

    rerender(
      <ErrorBoundary>
        <CrashOnce shouldCrash={false} />
      </ErrorBoundary>
    );
    fireEvent.click(screen.getByRole("button", { name: /Try Again/i }));
    expect(screen.getByText("Recovered cleanly")).toBeInTheDocument();
    spy.mockRestore();
  });
});
