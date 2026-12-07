import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, expect, it, vi, beforeEach } from "vitest";
import * as client from "../src/api/client";
import { ToastProvider } from "../src/hooks/useToast";
import { ReportDetailPage } from "../src/pages/ReportDetailPage";

describe("ReportDetailPage multi-format exports", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.spyOn(client, "apiRequest").mockResolvedValue({
      id: "art-exp-1",
      input_type: "text",
      title: "Export Check Article",
      author: "Editorial Desk",
      domain: "example.org",
      published_at: "2025-02-01",
      language: "en",
      primary_category: "Science",
      status: "verified",
      summary: "Verified summary.",
      word_count: 250,
      is_public_sample: false,
      is_demo_data: false,
      claims_count: 0,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      overall_verdict: "TRUE",
      raw_text: "Sample article text",
      cleaned_text: "Sample article text",
      extraction_method: "direct_text_input",
      claims: [],
    });
  });

  it("triggers CSV and Markdown downloads from report toolbar", async () => {
    const downloadSpy = vi.spyOn(client, "downloadReportFile").mockResolvedValue();
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });

    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter initialEntries={["/reports/art-exp-1"]}>
            <Routes>
              <Route path="/reports/:id" element={<ReportDetailPage />} />
            </Routes>
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );

    const csvBtn = await screen.findByRole("button", { name: /^CSV$/i });
    const mdBtn = screen.getByRole("button", { name: /^Markdown$/i });

    fireEvent.click(csvBtn);
    fireEvent.click(mdBtn);

    await waitFor(() => {
      expect(downloadSpy).toHaveBeenCalledWith("/articles/art-exp-1/report/csv", "truthtrack-report.csv");
      expect(downloadSpy).toHaveBeenCalledWith("/articles/art-exp-1/report/markdown", "truthtrack-report.md");
    });
  });
});
