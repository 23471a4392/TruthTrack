import { useRef } from "react";
import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { useSearchShortcut } from "../src/hooks/useSearchShortcut";

function SearchHarness() {
  const ref = useRef<HTMLInputElement>(null);
  useSearchShortcut(ref);
  return (
    <div>
      <input ref={ref} aria-label="Primary Search" />
      <input aria-label="Other Input" />
    </div>
  );
}

describe("useSearchShortcut", () => {
  it("focuses target search input on '/' outside editable fields", () => {
    render(<SearchHarness />);
    const primary = screen.getByLabelText("Primary Search");
    expect(document.activeElement).not.toBe(primary);

    fireEvent.keyDown(window, { key: "/" });
    expect(document.activeElement).toBe(primary);
  });
});
