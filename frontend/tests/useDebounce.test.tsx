import { describe, it, expect, vi } from "vitest";
import { render, screen, act } from "@testing-library/react";
import { useDebounce } from "../src/hooks/useDebounce";

function DebounceProbe({ val }: { val: string }) {
  const d = useDebounce(val, 200);
  return <span data-testid="out">{d}</span>;
}

describe("useDebounce", () => {
  it("delays value updates until quiet interval elapses", () => {
    vi.useFakeTimers();
    const { rerender } = render(<DebounceProbe val="a" />);
    expect(screen.getByTestId("out")).toHaveTextContent("a");

    rerender(<DebounceProbe val="climate" />);
    expect(screen.getByTestId("out")).toHaveTextContent("a");

    act(() => {
      vi.advanceTimersByTime(210);
    });
    expect(screen.getByTestId("out")).toHaveTextContent("climate");
    vi.useRealTimers();
  });
});
