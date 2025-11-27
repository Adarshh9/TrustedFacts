import { formatReliability } from "../utils/formatters.js";

function EvidenceCard({ item }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-wide text-slate-500">
            {item.fromFactCheck ? "Fact-check" : "SERP evidence"}
          </p>
          <h4 className="text-lg font-semibold text-white">{item.title || item.source || "Evidence"}</h4>
        </div>
        <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-300">
          Reliability {formatReliability(item.reliability)}
        </span>
      </div>
      <p className="mt-3 text-sm leading-relaxed text-slate-300">{item.snippet}</p>
      <div className="mt-4 flex flex-wrap gap-3 text-xs text-slate-400">
        {item.entailmentScore !== null && item.entailmentScore !== undefined && (
          <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-emerald-300">
            Entailment {Math.round(item.entailmentScore * 100)}%
          </span>
        )}
        {item.contradictionScore !== null && item.contradictionScore !== undefined && (
          <span className="rounded-full bg-rose-500/10 px-3 py-1 text-rose-300">
            Contradiction {Math.round(item.contradictionScore * 100)}%
          </span>
        )}
        {item.url && (
          <a
            href={item.url}
            target="_blank"
            rel="noreferrer"
            className="rounded-full bg-slate-800 px-3 py-1 text-slate-200 hover:text-accent"
          >
            Visit source ↗
          </a>
        )}
      </div>
    </div>
  );
}

export default EvidenceCard;
