import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { AuditActivityPanel } from "../src/components/AuditActivityPanel";

describe("AuditActivityPanel", () => {
  it("renders empty state and populated audit entries", () => {
    const { rerender } = render(<AuditActivityPanel entries={[]} />);
    expect(screen.getByText(/No audit events recorded yet/i)).toBeInTheDocument();

    rerender(
      <AuditActivityPanel
        entries={[
          { id: "1", action: "article_analyzed", resource_type: "article", created_at: "2025-02-01T10:00:00Z" },
        ]}
      />
    );
    expect(screen.getByText("article_analyzed")).toBeInTheDocument();
  });
});
