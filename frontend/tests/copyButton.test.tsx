import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { CopyButton } from "../src/components/CopyButton";

describe("CopyButton", () => {
  it("copies text to clipboard and displays confirmation label", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText } });

    render(<CopyButton text="India has the world's largest population." label="Copy Claim" />);
    fireEvent.click(screen.getByRole("button", { name: /Copy Claim/i }));

    await waitFor(() => {
      expect(writeText).toHaveBeenCalledWith("India has the world's largest population.");
      expect(screen.getByText("Copied")).toBeInTheDocument();
    });
  });
});
