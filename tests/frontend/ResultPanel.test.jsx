import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import ResultPanel from "../../frontend/src/components/ResultPanel.jsx";

const baseResult = {
  requestId: "123",
  claim: "Sample claim",
  verdict: "True",
  confidence: 0.91,
  notes: "Model-based assessment",
  timestamp: "2025-11-28T10:00:00.000Z",
  evidence: [
    {
      title: "WHO statement",
      source: "who.int",
      url: "https://www.who.int",
      snippet: "WHO confirmed the information.",
      reliability: 0.94,
      entailmentScore: 0.83,
      contradictionScore: 0.04,
      fromFactCheck: true,
    },
  ],
};

describe("ResultPanel", () => {
  it("renders verdict and evidence", () => {
    render(<ResultPanel result={baseResult} />);

    expect(screen.getByText(/True/i)).toBeInTheDocument();
    expect(screen.getByText(/Confidence 91.0%/i)).toBeInTheDocument();
    expect(screen.getByText(baseResult.claim)).toBeInTheDocument();
    expect(screen.getByText(/WHO statement/i)).toBeInTheDocument();
    expect(screen.getByText(/Entailment 83%/i)).toBeInTheDocument();
  });

  it("renders nothing when result is null", () => {
    const { container } = render(<ResultPanel result={null} />);
    expect(container).toBeEmptyDOMElement();
  });
});
