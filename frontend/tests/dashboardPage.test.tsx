import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { DashboardPage } from "../src/pages/DashboardPage";

describe("DashboardPage", () => {
  it("renders DB-backed KPI cards and recent reports", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({
            total_articles: 7,
            total_claims: 19,
            verified_claims: 12,
            false_claims: 3,
            misleading_claims: 2,
            unverified_claims: 2,
            verdict_distribution: [{ verdict: "TRUE", count: 12 }],
            category_breakdown: [{ category: "Environment", count: 8 }],
            weekly_trends: [{ date: "12-07", full_date: "2026-12-07", articles: 2, claims: 5 }],
            recent_reports: [
              {
                id: "rep-99",
                input_type: "text",
                title: "IPCC Climate Synthesis Check",
                primary_category: "Environment",
                status: "verified",
                summary: "Summary",
                word_count: 100,
                is_public_sample: false,
                is_demo_data: false,
                claims_count: 4,
                created_at: new Date().toISOString(),
                updated_at: new Date().toISOString(),
                overall_verdict: "TRUE",
                language: "en",
              },
            ],
            recent_activity: [],
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        )
      )
    );

    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <DashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );

    await waitFor(() => {
      expect(screen.getByText("19")).toBeInTheDocument();
      expect(screen.getByText("IPCC Climate Synthesis Check")).toBeInTheDocument();
    });
    vi.unstubAllGlobals();
  });
});
