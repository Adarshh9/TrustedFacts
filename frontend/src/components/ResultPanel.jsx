import EvidenceCard from "./EvidenceCard.jsx";
import { formatTimestamp } from "../utils/formatters.js";

function VerdictBadge({ verdict }) {
  const colorMap = {
    True: "bg-emerald-500/20 text-emerald-200",
    False: "bg-rose-500/20 text-rose-200",
    Uncertain: "bg-amber-500/20 text-amber-100",
  };
  return (
    <span className={`rounded-full px-4 py-1 text-sm font-semibold ${colorMap[verdict] || "bg-slate-700 text-slate-200"}`}>
      {verdict}
    </span>
  );
}

function ResultPanel({ result }) {
  if (!result) return null;

  return (
    <section className="space-y-6 rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm uppercase tracking-widest text-slate-400">Verdict</p>
          <div className="mt-2 flex items-center gap-3">
            <VerdictBadge verdict={result.verdict} />
            <span className="text-sm text-slate-300">Confidence {(result.confidence * 100).toFixed(1)}%</span>
          </div>
        </div>
        <div className="text-right text-sm text-slate-400">
          <p>Request ID: {result.requestId}</p>
          <p>{formatTimestamp(result.timestamp)}</p>
        </div>
      </div>

      <div>
        <p className="text-xs uppercase tracking-widest text-slate-500">Analyzed claim</p>
        <p className="mt-2 text-lg text-slate-100">{result.claim}</p>
        {result.notes && <p className="mt-1 text-sm text-slate-400">{result.notes}</p>}
      </div>

      <div className="space-y-4">
        <p className="text-xs uppercase tracking-widest text-slate-500">Evidence</p>
        {result.evidence?.length ? (
          result.evidence.map((item, idx) => (
            <EvidenceCard key={`${item.url || item.source || "evidence"}-${idx}`} item={item} />
          ))
        ) : (
          <p className="text-sm text-slate-400">No supporting evidence found.</p>
        )}
      </div>
    </section>
  );
}

export default ResultPanel;
