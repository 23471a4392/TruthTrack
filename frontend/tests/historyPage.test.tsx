import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ToastProvider } from "../src/hooks/useToast";
import { HistoryPage } from "../src/pages/HistoryPage";

describe("HistoryPage", () => {
  it("renders history table, selects rows, and opens bulk delete confirmation", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({
            total: 1,
            page: 1,
            page_size: 20,
            items: [
              {
                id: "hist-1",
                article_id: "art-1",
                title_snapshot: "Population Report Audit",
                category_snapshot: "Politics",
                overall_verdict: "TRUE",
                claims_count: 2,
                verified_true_count: 2,
                false_or_misleading_count: 0,
                unverified_count: 0,
                credibility_score: 82,
                created_at: new Date().toISOString(),
              },
            ],
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        )
      )
    );

    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <HistoryPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );

    await waitFor(() => {
      expect(screen.getByText("Population Report Audit")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByLabelText("Select Population Report Audit"));
    fireEvent.click(screen.getByRole("button", { name: /Delete Selected \(1\)/i }));
    expect(screen.getByRole("dialog")).toHaveTextContent(/Bulk Delete Reports/i);
    vi.unstubAllGlobals();
  });
});
