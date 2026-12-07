import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "../src/hooks/useAuth";
import { ToastProvider } from "../src/hooks/useToast";
import { SettingsPage } from "../src/pages/SettingsPage";

describe("SettingsPage", () => {
  beforeEach(() => {
    localStorage.setItem("truthtrack_token", "fake-jwt");
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = typeof input === "string" ? input : input.toString();
        if (url.includes("/auth/me")) {
          return new Response(
            JSON.stringify({
              id: "u1",
              email: "mira@example.org",
              username: "mira",
              role: "analyst",
              is_active: true,
              created_at: new Date().toISOString(),
              profile: { full_name: "Mira Kapoor", organization: "Desk", bio: "Fact checker", avatar_url: "" },
              settings: { theme: "light", email_notifications: true, weekly_digest: false, save_history_default: true, share_anonymized_metrics: false, preferred_language: "en" },
            }),
            { status: 200, headers: { "Content-Type": "application/json" } }
          );
        }
        return new Response(
          JSON.stringify({
            demo_mode: true,
            providers: {
              google_factcheck: { configured: false, mode: "local_corpus", description: "Local fact-check corpus" },
            },
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      })
    );
  });

  it("displays researcher profile, provider status, and account deletion dialog", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <AuthProvider>
            <MemoryRouter>
              <SettingsPage />
            </MemoryRouter>
          </AuthProvider>
        </ToastProvider>
      </QueryClientProvider>
    );

    await waitFor(() => {
      expect(screen.getByDisplayValue("Mira Kapoor")).toBeInTheDocument();
      expect(screen.getByText(/DEMO \/ LOCAL MODE/i)).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: /Delete Account/i }));
    expect(screen.getByRole("dialog")).toHaveTextContent(/Permanently Delete Account/i);
  });
});
