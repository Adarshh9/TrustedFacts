function LoadingSpinner({ label = "Analyzing" }) {
  return (
    <div className="flex items-center gap-3 rounded-2xl border border-slate-800 bg-slate-900/70 px-4 py-3 text-slate-200">
      <span className="h-3 w-3 animate-ping rounded-full bg-accent" />
      <p className="text-sm font-medium">{label}...</p>
    </div>
  );
}

export default LoadingSpinner;
