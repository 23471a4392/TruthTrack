import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { PaginationControls } from "../src/components/PaginationControls";

describe("PaginationControls", () => {
  it("navigates between pages and disables boundaries", () => {
    const onChange = vi.fn();
    render(<PaginationControls page={1} pageSize={10} total={25} onPageChange={onChange} />);

    expect(screen.getByText(/Page 1 of 3 \(25 total\)/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Previous page/i })).toBeDisabled();

    fireEvent.click(screen.getByRole("button", { name: /Next page/i }));
    expect(onChange).toHaveBeenCalledWith(2);
  });
});
