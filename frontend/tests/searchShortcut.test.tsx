import { useRef } from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useSearchShortcut } from "../src/hooks/useSearchShortcut";

function SearchHarness() {
  const inputRef = useRef<HTMLInputElement | null>(null);
  useSearchShortcut(inputRef);
  return (
    <div>
      <input ref={inputRef} aria-label="Search input" />
      <textarea aria-label="Notes field" />
    </div>
  );
}

describe("useSearchShortcut", () => {
  it("focuses search input on slash key outside inputs and Ctrl+K anywhere", () => {
    render(<SearchHarness />);
    const input = screen.getByLabelText("Search input") as HTMLInputElement;
    const notes = screen.getByLabelText("Notes field");

    fireEvent.keyDown(document.body, { key: "/" });
    expect(document.activeElement).toBe(input);

    notes.focus();
    expect(document.activeElement).toBe(notes);
    fireEvent.keyDown(notes, { key: "/" });
    expect(document.activeElement).toBe(notes);

    fireEvent.keyDown(notes, { key: "k", ctrlKey: true });
    expect(document.activeElement).toBe(input);
  });
});
