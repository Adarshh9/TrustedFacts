import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import ClaimForm from "../../frontend/src/components/ClaimForm.jsx";

describe("ClaimForm", () => {
  beforeEach(() => {
    window.alert = vi.fn();
  });

  it("submits text claims", () => {
    const handleSubmit = vi.fn();
    render(<ClaimForm onSubmit={handleSubmit} loading={false} />);

    fireEvent.change(screen.getByLabelText(/Claim text/i), {
      target: { value: "Sample claim" },
    });

    fireEvent.submit(screen.getByRole("button", { name: /verify claim/i }));

    expect(handleSubmit).toHaveBeenCalledTimes(1);
    expect(handleSubmit).toHaveBeenCalledWith({
      claimText: "Sample claim",
      claimUrl: "",
      imageFile: null,
    });
  });

  it("alerts when no data provided", () => {
    const handleSubmit = vi.fn();
    render(<ClaimForm onSubmit={handleSubmit} loading={false} />);

    fireEvent.submit(screen.getByRole("button", { name: /verify claim/i }));

    expect(window.alert).toHaveBeenCalledWith(
      "Please provide text, a URL, or an image to analyze."
    );
    expect(handleSubmit).not.toHaveBeenCalled();
  });
});
