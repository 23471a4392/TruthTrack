import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { CheckCircle2 } from "lucide-react";
import { StatCard } from "../src/components/StatCard";

describe("StatCard", () => {
  it("renders label, metric value, and optional hint", () => {
    render(<StatCard label="Verified Claims" value={42} icon={CheckCircle2} hint="Updated from DB" tone="primary" />);
    expect(screen.getByText("Verified Claims")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
    expect(screen.getByText("Updated from DB")).toBeInTheDocument();
  });
});
