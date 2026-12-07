import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ToastProvider } from "../src/hooks/useToast";
import { AnalyzePage } from "../src/pages/AnalyzePage";

describe("AnalyzePage", () => {
  it("validates URL input and loads sample text preset", () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <AnalyzePage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );

    fireEvent.click(screen.getByRole("button", { name: /Extract & Verify Article/i }));
    expect(screen.getByRole("alert")).toHaveTextContent(/valid http/i);

    fireEvent.click(screen.getByRole("button", { name: /^Paste Article Text$/i }));
    fireEvent.click(screen.getByRole("button", { name: /Load Sample/i }));
    expect(screen.getByLabelText(/Article Headline/i)).toHaveValue("2024 Global Climate & Demographic Milestones");
  });
});
