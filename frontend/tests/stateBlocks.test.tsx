import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { EmptyState, ErrorBanner, SkeletonRows } from "../src/components/StateBlocks";

describe("StateBlocks", () => {
  it("renders SkeletonRows, ErrorBanner retry callback, and EmptyState action", () => {
    render(<SkeletonRows count={2} />);
    expect(screen.getByLabelText("Loading content")).toHaveAttribute("aria-busy", "true");

    const onRetry = vi.fn();
    render(<ErrorBanner message="Network timeout" onRetry={onRetry} />);
    expect(screen.getByRole("alert")).toHaveTextContent("Network timeout");
    fireEvent.click(screen.getByRole("button", { name: /Retry/i }));
    expect(onRetry).toHaveBeenCalledTimes(1);

    render(<EmptyState title="Nothing here" description="Try another filter" action={<button>Reset</button>} />);
    expect(screen.getByText("Nothing here")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reset" })).toBeInTheDocument();
  });
});
