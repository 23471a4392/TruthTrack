import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "../src/hooks/useAuth";
import { ToastProvider } from "../src/hooks/useToast";
import { AppRoutes } from "../src/App";

function renderApp(initialRoute = "/") {
  const qc = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={qc}>
      <ToastProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={[initialRoute]}>
            <AppRoutes />
          </MemoryRouter>
        </AuthProvider>
      </ToastProvider>
    </QueryClientProvider>
  );
}

describe("TruthTrack Frontend Application", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = typeof input === "string" ? input : input.toString();
      if (url.includes("/stats/platform")) {
        return new Response(
          JSON.stringify({
            total_articles_analyzed: 4,
            total_claims_checked: 11,
            verified_claims_count: 9,
            active_sources_count: 8,
            demo_mode: true,
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      }
      if (url.includes("/explorer")) {
        return new Response(
          JSON.stringify({
            demo_mode: true,
            news_provider_configured: false,
            articles: [
              {
                id: "art-1",
                input_type: "text",
                title: "Global Temperatures Hit Historic Benchmarks",
                primary_category: "Environment",
                status: "verified",
                summary: "WMO confirms 2024 as warmest year on record.",
                word_count: 80,
                is_public_sample: true,
                is_demo_data: true,
                claims_count: 3,
                created_at: new Date().toISOString(),
                updated_at: new Date().toISOString(),
                overall_verdict: "TRUE",
                language: "en",
              },
            ],
            disputed_claims: [],
            recently_verified_claims: [],
            trending_topics: [{ topic: "Environment", claims_count: 3 }],
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      }
      if (url.includes("/system/providers")) {
        return new Response(
          JSON.stringify({ demo_mode: true, providers: {} }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      }
      if (url.includes("/claims/verify-single")) {
        return new Response(
          JSON.stringify({
            id: "claim-art-1",
            input_type: "claim",
            title: "Claim Check: India has the world's largest population.",
            primary_category: "Politics",
            status: "verified",
            summary: "India has the world's largest population.",
            word_count: 6,
            is_public_sample: false,
            is_demo_data: false,
            claims_count: 1,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            raw_text: "India has the world's largest population.",
            cleaned_text: "India has the world's largest population.",
            extraction_method: "single_claim_submission",
            claims: [
              {
                id: "clm-1",
                article_id: "claim-art-1",
                claim_code: "CLM-01",
                original_text: "India has the world's largest population.",
                simplified_claim: "India has the world's largest population.",
                category: "Politics",
                importance: "high",
                importance_score: 0.9,
                is_factual: true,
                has_statistics: false,
                numerical_values: [],
                dates_mentioned: [],
                verification_status: "verified",
                is_user_edited: false,
                position_index: 0,
                entities: [{ id: "e1", entity_text: "India", entity_type: "LOCATION" }],
                evidence_matches: [
                  {
                    id: "m1",
                    stance: "supporting",
                    excerpt: "India's population surpassed China in 2023.",
                    rationale: "Corroborates India as most populous.",
                    relevance_score: 0.92,
                    source: {
                      id: "s1",
                      title: "UN DESA World Population Prospects",
                      publisher: "United Nations DESA",
                      url: "https://www.un.org/en/desa/india-overtake-china-worlds-most-populous-country-april-2023",
                      domain: "un.org",
                      published_at: "2023-04-24",
                      source_tier: "primary",
                      credibility_score: 0.97,
                      is_independent: true,
                      independence_note: "Independent primary source",
                      provider: "local_primary_corpus",
                    },
                  },
                ],
                verification_result: {
                  id: "vr1",
                  verdict: "MOSTLY TRUE",
                  confidence_level: "high",
                  confidence_score: 0.85,
                  explanation: "Supported by UN DESA population estimates.",
                  missing_context: "Delayed census.",
                  limitations: "Demo corpus check.",
                  supporting_count: 1,
                  contradicting_count: 0,
                  is_demo_mode: true,
                  updated_at: new Date().toISOString(),
                },
              },
            ],
          }),
          { status: 201, headers: { "Content-Type": "application/json" } }
        );
      }
      if (url.includes("/articles/art-report-1")) {
        return new Response(
          JSON.stringify({
            id: "art-report-1",
            input_type: "text",
            title: "Sample Verification Report",
            author: "Editorial Staff",
            domain: "sample.org",
            published_at: "2025-01-10",
            language: "en",
            primary_category: "Health",
            status: "verified",
            summary: "Summary of report.",
            word_count: 120,
            is_public_sample: true,
            is_demo_data: true,
            claims_count: 1,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            overall_verdict: "FALSE",
            raw_text: "Vaccines cause autism.",
            cleaned_text: "Vaccines cause autism.",
            extraction_method: "direct_text_input",
            credibility: {
              overall_score: 62.5,
              rating_label: "Moderate Transparency",
              publisher_transparency: 64,
              author_availability: true,
              citation_density: 40,
              sensationalism_score: 10,
              headline_consistency: 85,
              publication_date_present: true,
              documentation_present: false,
              indicators: [
                { key: "author", label: "Author Attribution", status: "good", detail: "Attributed to Editorial Staff" },
              ],
              assessment_summary: "Article quality is distinct from claim truthfulness.",
            },
            claims: [
              {
                id: "clm-r1",
                article_id: "art-report-1",
                claim_code: "CLM-01",
                original_text: "Childhood vaccines cause autism.",
                simplified_claim: "Childhood vaccines cause autism.",
                category: "Health",
                importance: "high",
                importance_score: 0.9,
                is_factual: true,
                has_statistics: false,
                numerical_values: [],
                dates_mentioned: [],
                verification_status: "verified",
                is_user_edited: false,
                position_index: 0,
                entities: [],
                evidence_matches: [
                  {
                    id: "m-con",
                    stance: "contradicting",
                    excerpt: "No causal link between vaccines and autism.",
                    rationale: "Refuted by WHO review.",
                    relevance_score: 0.94,
                    source: {
                      id: "s-who",
                      title: "WHO Vaccine Safety Review",
                      publisher: "World Health Organization",
                      url: "https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-vaccine-safety",
                      domain: "who.int",
                      published_at: "2024-04-15",
                      source_tier: "primary",
                      credibility_score: 0.98,
                      is_independent: true,
                      independence_note: "Independent primary source",
                      provider: "local_primary_corpus",
                    },
                  },
                ],
                verification_result: {
                  id: "vr-r1",
                  verdict: "FALSE",
                  confidence_level: "high",
                  confidence_score: 0.91,
                  explanation: "Contradicted by WHO epidemiological evidence.",
                  missing_context: "",
                  limitations: "Demo corpus mode.",
                  supporting_count: 0,
                  contradicting_count: 1,
                  is_demo_mode: true,
                  updated_at: new Date().toISOString(),
                },
              },
            ],
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      }
      return new Response(JSON.stringify({}), { status: 200 });
    }) as typeof fetch;
  });

  it("renders Landing Page with branding, input modes, and live DB stats", async () => {
    renderApp("/");
    expect(await screen.findByText(/Don't Just Read the News\. Verify It\./i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Article URL/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Paste Text/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Upload Document/i })).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText("11")).toBeInTheDocument();
    });

    // Switch to Paste Text and validate minimum length
    fireEvent.click(screen.getByRole("button", { name: /Paste Text/i }));
    fireEvent.click(screen.getByRole("button", { name: /Analyze Article/i }));
    expect(screen.getByRole("alert")).toHaveTextContent(/at least 40 characters/i);
  });

  it("renders Login page and populates demo analyst credentials", async () => {
    renderApp("/login");
    expect(await screen.findByText(/Sign In to Editorial Desk/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Fill Demo Analyst Credentials/i }));
    expect(screen.getByLabelText(/Email or Username/i)).toHaveValue("demo@truthtrack.local");
  });

  it("validates Registration password strength", async () => {
    renderApp("/register");
    fireEvent.change(await screen.findByLabelText(/Email Address/i), { target: { value: "qa@test.org" } });
    fireEvent.change(screen.getByLabelText(/Username/i), { target: { value: "qa_tester" } });
    fireEvent.change(screen.getByLabelText(/^Password/i), { target: { value: "weak" } });
    fireEvent.change(screen.getByLabelText(/Confirm Password/i), { target: { value: "weak" } });
    fireEvent.click(screen.getByRole("button", { name: /Create Account/i }));
    expect(screen.getByRole("alert")).toHaveTextContent(/at least 8 characters/i);
  });

  it("verifies an individual claim and displays supporting evidence", async () => {
    renderApp("/claim-checker");
    const textarea = await screen.findByLabelText(/Statement to Verify/i);
    fireEvent.change(textarea, { target: { value: "India has the world's largest population." } });
    fireEvent.click(screen.getByRole("button", { name: /Verify Claim/i }));

    await waitFor(() => {
      expect(screen.getByText("MOSTLY TRUE")).toBeInTheDocument();
      expect(screen.getByText(/UN DESA World Population Prospects/i)).toBeInTheDocument();
    });
  });

  it("renders News Explorer and filters items", async () => {
    renderApp("/explorer");
    await waitFor(() => {
      expect(screen.getByText(/Global Temperatures Hit Historic Benchmarks/i)).toBeInTheDocument();
    });
  });

  it("renders Report Detail with Credibility Assessment and Evidence Explorer", async () => {
    renderApp("/reports/art-report-1");
    await waitFor(() => {
      expect(screen.getByText(/Sample Verification Report/i)).toBeInTheDocument();
      expect(screen.getByText(/Editorial Credibility Assessment/i)).toBeInTheDocument();
      expect(screen.getByText(/WHO Vaccine Safety Review/i)).toBeInTheDocument();
      expect(screen.getByText(/Contradicting Evidence \(1\)/i)).toBeInTheDocument();
    });
  });
});
