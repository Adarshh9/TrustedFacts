import { useState } from "react";
import ClaimForm from "../components/ClaimForm.jsx";
import ResultPanel from "../components/ResultPanel.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import { analyzeClaim } from "../utils/api.js";

function HomePage() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (payload) => {
    setError(null);
    setLoading(true);
    setResult(null);
    try {
      const response = await analyzeClaim(payload);
      setResult(response);
    } catch (err) {
      const message = err.response?.data?.detail || err.message || "Unable to analyze claim.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 px-4 py-10 text-white">
      <div className="mx-auto max-w-5xl space-y-8">
        <header className="space-y-4 text-center">
          <p className="text-sm uppercase tracking-[0.4em] text-slate-400">TrustedFact</p>
          <h1 className="text-4xl font-bold leading-tight text-white">
            Verify breaking claims with open evidence
          </h1>
          <p className="text-base text-slate-300">
            Paste a statement, drop a link, or upload an image. TrustedFact pulls fact-checks, credible
            sources, and lightweight model verdicts—no large proprietary LLMs involved.
          </p>
        </header>

        <ClaimForm onSubmit={handleSubmit} loading={loading} />

        {loading && <LoadingSpinner />}
        {error && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-rose-100">
            {error}
          </div>
        )}

        <ResultPanel result={result} />
      </div>
    </main>
  );
}

export default HomePage;
